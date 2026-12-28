"""Train one Transformer run and evaluate it on the test set.

    python train.py                      # the base setting
    python train.py --name heads1 --n_heads 1
    python train.py --epochs 2 --name smoke   # quick check

Paper Section 5: Adam (beta1 0.9, beta2 0.98, eps 1e-9), warm-up learning-rate schedule,
residual dropout 0.1, label smoothing 0.1; Section 6.1: checkpoint averaging, beam search.
"""
import copy
import json
import math
import random
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

from config import get_config, to_dict
from data import (PAD, collate, encode_df, load_bpe, load_pairs, make_batches,
                  split_by_source, train_bpe)
from evaluate import score_translations, translate_texts
from transformer import Transformer, count_parameters


def set_seed(seed):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def noam_lr(step, d_model, warmup, factor=1.0):
    """lrate = d_model^-0.5 * min(step^-0.5, step * warmup^-1.5)   (paper equation 3)."""
    step = max(step, 1)
    return factor * d_model ** -0.5 * min(step ** -0.5, step * warmup ** -1.5)


def prepare_data(cfg):
    """Load, split and build BPE once; every run (incl. ablations) reuses the same files."""
    data_dir = Path("data")
    split_dir = data_dir / "splits"
    bpe_prefix = data_dir / f"bpe{cfg.vocab_size}"
    if not (split_dir / "train.tsv").exists():
        split_dir.mkdir(parents=True, exist_ok=True)
        df = load_pairs(cfg.data_file, cfg.max_words)
        train, val, test = split_by_source(df, cfg.val_size, cfg.test_size, cfg.seed)
        for name, part in (("train", train), ("val", val), ("test", test)):
            part.to_csv(split_dir / f"{name}.tsv", sep="\t", index=False)
        print(f"pairs: {len(df):,}  train {len(train):,}  val {len(val):,}  test {len(test):,}")
    train, val, test = (pd.read_csv(split_dir / f"{n}.tsv", sep="\t", dtype=str, keep_default_na=False)
                        for n in ("train", "val", "test"))
    sp = load_bpe(bpe_prefix) if Path(f"{bpe_prefix}.model").exists() else train_bpe(train, bpe_prefix, cfg.vocab_size)
    return train, val, test, sp


def run_epoch(model, pairs, batches, device, criterion, optimizer=None, scheduler=None, scaler=None, cfg=None):
    training = optimizer is not None
    model.train(training)
    total_loss, total_tokens = 0.0, 0
    use_amp = bool(cfg and cfg.amp and device.type == "cuda")
    for idx in batches:
        src, tgt_in, tgt_out = collate(pairs, idx, device)
        with torch.set_grad_enabled(training), torch.autocast(device.type, dtype=torch.float16, enabled=use_amp):
            logits = model(src, tgt_in)
            loss = criterion(logits.reshape(-1, logits.size(-1)).float(), tgt_out.reshape(-1))
        n_tokens = (tgt_out != PAD).sum().item()
        if training:
            optimizer.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            nn.utils.clip_grad_norm_(model.parameters(), cfg.grad_clip)
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()
        total_loss += loss.item() * n_tokens
        total_tokens += n_tokens
    return total_loss / total_tokens


def average_state_dicts(states):
    avg = copy.deepcopy(states[0])
    for k in avg:
        if avg[k].is_floating_point():
            avg[k] = sum(s[k] for s in states) / len(states)
    return avg


def main(cfg=None):
    cfg = cfg or get_config()
    set_seed(cfg.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    out_dir = Path("results") / cfg.name
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "config.json").write_text(json.dumps(to_dict(cfg), indent=2))

    train_df, val_df, test_df, sp = prepare_data(cfg)
    train_pairs = encode_df(train_df, sp, cfg.max_len)
    val_pairs = encode_df(val_df, sp, cfg.max_len)

    model = Transformer(sp.get_piece_size(), cfg.d_model, cfg.n_heads, cfg.n_layers, cfg.d_ff,
                        cfg.dropout, cfg.max_len, PAD, cfg.scale_attention, cfg.pos_encoding,
                        cfg.tie_weights).to(device)
    n_params = count_parameters(model)
    print(f"[{cfg.name}] device={device}  parameters={n_params:,}")

    optimizer = torch.optim.Adam(model.parameters(), lr=1.0, betas=(0.9, 0.98), eps=1e-9)
    scheduler = torch.optim.lr_scheduler.LambdaLR(
        optimizer, lambda step: noam_lr(step + 1, cfg.d_model, cfg.warmup_steps, cfg.lr_factor))
    scaler = torch.amp.GradScaler(device.type, enabled=(cfg.amp and device.type == "cuda"))
    train_criterion = nn.CrossEntropyLoss(ignore_index=PAD, label_smoothing=cfg.label_smoothing)
    eval_criterion = nn.CrossEntropyLoss(ignore_index=PAD)   # no smoothing: comparable across runs

    log, last_states = [], []
    val_batches = make_batches(val_pairs, cfg.batch_size, shuffle=False)
    start = time.time()
    for epoch in range(1, cfg.epochs + 1):
        t0 = time.time()
        batches = make_batches(train_pairs, cfg.batch_size, shuffle=True, seed=cfg.seed + epoch)
        train_loss = run_epoch(model, train_pairs, batches, device, train_criterion,
                               optimizer, scheduler, scaler, cfg)
        val_loss = run_epoch(model, val_pairs, val_batches, device, eval_criterion, cfg=cfg)
        lr = optimizer.param_groups[0]["lr"]
        log.append({"epoch": epoch, "train_loss": train_loss, "val_loss": val_loss,
                    "val_ppl": math.exp(min(val_loss, 20)), "lr": lr, "seconds": time.time() - t0})
        print(f"[{cfg.name}] epoch {epoch:3d}  train {train_loss:.3f}  val {val_loss:.3f}  "
              f"ppl {math.exp(min(val_loss, 20)):7.2f}  lr {lr:.2e}  {time.time() - t0:.0f}s")
        pd.DataFrame(log).to_csv(out_dir / "log.csv", index=False)
        last_states.append({k: v.detach().cpu().clone() for k, v in model.state_dict().items()})
        last_states = last_states[-cfg.average_last:]

    # Checkpoint averaging (paper Section 6.1): average the weights of the last epochs
    model.load_state_dict(average_state_dicts(last_states))
    torch.save(model.state_dict(), out_dir / "model.pt")
    val_loss_avg = run_epoch(model, val_pairs, val_batches, device, eval_criterion, cfg=cfg)

    # Test set: greedy and beam search
    src_texts, refs = test_df["en"].tolist(), test_df["mr"].tolist()
    greedy = translate_texts(model, sp, src_texts, device, method="greedy", cfg=cfg)
    beam = translate_texts(model, sp, src_texts, device, method="beam", cfg=cfg)
    metrics = {"name": cfg.name, "parameters": n_params, "epochs": cfg.epochs,
               "val_loss_averaged": val_loss_avg, "val_ppl_averaged": math.exp(min(val_loss_avg, 20)),
               "train_minutes": (time.time() - start) / 60,
               **{f"greedy_{k}": v for k, v in score_translations(greedy, refs).items()},
               **{f"beam_{k}": v for k, v in score_translations(beam, refs).items()}}
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2))
    pd.DataFrame({"english": src_texts, "reference": refs, "greedy": greedy, "beam": beam}) \
        .to_csv(out_dir / "test_translations.tsv", sep="\t", index=False)
    print(f"[{cfg.name}] TEST  greedy BLEU {metrics['greedy_bleu']:.2f} chrF {metrics['greedy_chrf']:.2f} | "
          f"beam BLEU {metrics['beam_bleu']:.2f} chrF {metrics['beam_chrf']:.2f}")
    return metrics


if __name__ == "__main__":
    main()
