"""Sanity check before real data: can the Transformer learn to REVERSE a sequence of digits?

    python toy_reverse.py            # should reach ~100% exact-match accuracy in a few minutes

Reversing needs attention (output position 1 must look at the LAST input position), so if this
works, attention, masking and decoding all work.
"""
import torch
import torch.nn as nn

from transformer import Transformer

PAD, BOS, EOS = 0, 1, 2          # tokens 3..12 are the digits 0..9
VOCAB = 13


def make_batch(n, device, min_len=4, max_len=12):
    srcs, tgts = [], []
    for _ in range(n):
        length = torch.randint(min_len, max_len + 1, (1,)).item()
        seq = torch.randint(3, VOCAB, (length,)).tolist()
        srcs.append(torch.tensor(seq + [EOS]))
        tgts.append(torch.tensor([BOS] + seq[::-1] + [EOS]))
    pad = lambda xs: nn.utils.rnn.pad_sequence(xs, batch_first=True, padding_value=PAD).to(device)
    return pad(srcs), pad(tgts)


def main(steps=1500, device=None):
    device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.manual_seed(0)
    model = Transformer(VOCAB, d_model=64, n_heads=4, n_layers=2, d_ff=256, dropout=0.1, pad_id=PAD).to(device)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3, betas=(0.9, 0.98), eps=1e-9)
    loss_fn = nn.CrossEntropyLoss(ignore_index=PAD)
    for step in range(1, steps + 1):
        model.train()
        src, tgt = make_batch(64, device)
        logits = model(src, tgt[:, :-1])
        loss = loss_fn(logits.reshape(-1, VOCAB), tgt[:, 1:].reshape(-1))
        opt.zero_grad(); loss.backward(); opt.step()
        if step % 250 == 0:
            src, tgt = make_batch(200, device)
            acc = accuracy(model, src, tgt)
            print(f"step {step:5d}  loss {loss.item():.4f}  exact-match accuracy {acc:.1%}")
    return acc


@torch.no_grad()
def accuracy(model, src, tgt):
    from transformer import make_src_mask, make_tgt_mask
    model.eval()
    src_mask = make_src_mask(src, PAD)
    memory = model.encode(src, src_mask)
    ys = torch.full((src.size(0), 1), BOS, dtype=torch.long, device=src.device)
    for _ in range(tgt.size(1) - 1):
        logits = model.decode(ys, memory, src_mask, make_tgt_mask(ys, PAD))
        ys = torch.cat([ys, logits[:, -1].argmax(-1, keepdim=True)], dim=1)
    target = tgt[:, 1:]
    mask = target != PAD
    correct = ((ys[:, 1:] == target) | ~mask).all(dim=1)
    return correct.float().mean().item()


if __name__ == "__main__":
    main()
