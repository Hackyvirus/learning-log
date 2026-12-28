"""Translate and score. BLEU = the paper's metric; chrF = character-level F-score, fairer for
languages with rich word endings like Marathi.

Translate your own sentence with a trained run:
    python evaluate.py --run results/base --sentence "Where is the station?"
"""
import argparse
import json
from pathlib import Path

import sacrebleu
import torch

from data import EOS, PAD, load_bpe
from translate import beam_search, greedy_decode


def score_translations(hypotheses, references):
    return {"bleu": sacrebleu.corpus_bleu(hypotheses, [references]).score,
            "chrf": sacrebleu.corpus_chrf(hypotheses, [references]).score}


@torch.no_grad()
def translate_texts(model, sp, texts, device, method="greedy", cfg=None, batch_size=128):
    max_len = cfg.max_len if cfg else 128
    max_extra = cfg.max_decode_extra if cfg else 20
    encoded = [sp.encode(t)[: max_len - 1] + [EOS] for t in texts]
    outputs = [None] * len(texts)
    if method == "greedy":
        order = sorted(range(len(texts)), key=lambda i: len(encoded[i]))
        for s in range(0, len(order), batch_size):
            idx = order[s:s + batch_size]
            src = torch.nn.utils.rnn.pad_sequence([torch.tensor(encoded[i]) for i in idx],
                                                  batch_first=True, padding_value=PAD).to(device)
            for i, ids in zip(idx, greedy_decode(model, src, max_extra)):
                outputs[i] = sp.decode(ids)
    else:
        beam = cfg.beam_size if cfg else 4
        alpha = cfg.length_penalty if cfg else 0.6
        for i, ids in enumerate(encoded):
            src = torch.tensor([ids], device=device)
            outputs[i] = sp.decode(beam_search(model, src, beam, alpha, max_extra))
    return outputs


def load_run(run_dir, device):
    from config import Config
    from transformer import Transformer
    cfg = Config(**json.loads((Path(run_dir) / "config.json").read_text()))
    sp = load_bpe(Path("data") / f"bpe{cfg.vocab_size}")
    model = Transformer(sp.get_piece_size(), cfg.d_model, cfg.n_heads, cfg.n_layers, cfg.d_ff,
                        cfg.dropout, cfg.max_len, PAD, cfg.scale_attention, cfg.pos_encoding,
                        cfg.tie_weights).to(device)
    model.load_state_dict(torch.load(Path(run_dir) / "model.pt", map_location=device))
    model.eval()
    return model, sp, cfg


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="results/base")
    ap.add_argument("--sentence", required=True)
    args = ap.parse_args()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, sp, cfg = load_run(args.run, device)
    print("greedy:", translate_texts(model, sp, [args.sentence], device, "greedy", cfg)[0])
    print("beam  :", translate_texts(model, sp, [args.sentence], device, "beam", cfg)[0])
