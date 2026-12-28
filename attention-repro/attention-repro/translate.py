"""Decoding: greedy search and beam search with a length penalty (paper Section 6.1)."""
import torch

from data import BOS, EOS, PAD
from transformer import make_src_mask, make_tgt_mask


@torch.no_grad()
def greedy_decode(model, src, max_extra=20):
    """Batched greedy decoding. src: (batch, src_len). Returns lists of token ids (no BOS/EOS)."""
    model.eval()
    src_mask = make_src_mask(src, PAD)
    memory = model.encode(src, src_mask)
    b = src.size(0)
    ys = torch.full((b, 1), BOS, dtype=torch.long, device=src.device)
    done = torch.zeros(b, dtype=torch.bool, device=src.device)
    for _ in range(src.size(1) + max_extra):
        logits = model.decode(ys, memory, src_mask, make_tgt_mask(ys, PAD))
        nxt = logits[:, -1].argmax(-1)
        nxt = nxt.masked_fill(done, PAD)
        ys = torch.cat([ys, nxt.unsqueeze(1)], dim=1)
        done |= nxt == EOS
        if done.all():
            break
    out = []
    for row in ys[:, 1:].tolist():
        row = [t for t in row if t != PAD]
        out.append(row[: row.index(EOS)] if EOS in row else row)
    return out


def _length_penalty(length, alpha):
    # Wu et al. (2016) GNMT length penalty, which the paper uses with alpha = 0.6
    return ((5 + length) / 6) ** alpha


@torch.no_grad()
def beam_search(model, src, beam_size=4, alpha=0.6, max_extra=20):
    """Beam search for ONE sentence. src: (1, src_len). Returns list of token ids."""
    model.eval()
    src_mask = make_src_mask(src, PAD)
    memory = model.encode(src, src_mask)
    beams = [([BOS], 0.0)]                      # (tokens, total log-probability)
    finished = []
    for _ in range(src.size(1) + max_extra):
        ys = torch.tensor([t for t, _ in beams], device=src.device)
        mem = memory.expand(len(beams), -1, -1)
        smask = src_mask.expand(len(beams), -1, -1, -1)
        logp = torch.log_softmax(model.decode(ys, mem, smask, make_tgt_mask(ys, PAD))[:, -1].float(), -1)
        candidates = []
        for i, (tokens, score) in enumerate(beams):
            top = torch.topk(logp[i], beam_size)
            for lp, tok in zip(top.values.tolist(), top.indices.tolist()):
                candidates.append((tokens + [tok], score + lp))
        candidates.sort(key=lambda c: c[1], reverse=True)
        beams = []
        for tokens, score in candidates:
            if tokens[-1] == EOS:
                finished.append((tokens, score / _length_penalty(len(tokens) - 1, alpha)))
            else:
                beams.append((tokens, score))
            if len(beams) == beam_size:
                break
        if not beams or len(finished) >= beam_size:
            break
    if not finished:                            # nothing ended with EOS: take the best open beam
        finished = [(t, s / _length_penalty(len(t) - 1, alpha)) for t, s in beams]
    best = max(finished, key=lambda f: f[1])[0]
    return [t for t in best[1:] if t not in (EOS, PAD)]
