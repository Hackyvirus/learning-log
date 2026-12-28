"""Run with:  python -m pytest -q tests"""
import math
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from numpy_reference import attention_numpy, positional_encoding_numpy  # noqa: E402
from transformer import (MultiHeadAttention, Transformer, make_src_mask, make_tgt_mask,  # noqa: E402
                         scaled_dot_product_attention, sinusoidal_table)


def test_worked_example_from_my_notes():
    """The 2-token example done by hand: weights [[0.5, 0.5], [0.33, 0.67]]."""
    x = torch.tensor([[1.0, 0.0], [1.0, 1.0]]).view(1, 1, 2, 2)
    out, w = scaled_dot_product_attention(x, x, x)
    assert torch.allclose(w[0, 0], torch.tensor([[0.5, 0.5], [0.3302, 0.6698]]), atol=1e-3)
    assert torch.allclose(out[0, 0], torch.tensor([[1.0, 0.5], [1.0, 0.6698]]), atol=1e-3)


def test_matches_my_numpy_version():
    rng = np.random.default_rng(0)
    q, k, v = (rng.normal(size=(5, 8)) for _ in range(3))
    np_out = attention_numpy(q, k, v)
    t = lambda a: torch.tensor(a, dtype=torch.float64).view(1, 1, *a.shape)
    torch_out, _ = scaled_dot_product_attention(t(q), t(k), t(v))
    assert np.allclose(torch_out[0, 0].numpy(), np_out)


def test_positional_encoding_matches_numpy_and_formula():
    pe = sinusoidal_table(50, 16)
    assert np.allclose(pe.numpy(), positional_encoding_numpy(50, 16), atol=1e-6)
    pos, i = 7, 3
    assert math.isclose(pe[pos, 2 * i].item(), math.sin(pos / 10000 ** (2 * i / 16)), abs_tol=1e-6)
    assert math.isclose(pe[pos, 2 * i + 1].item(), math.cos(pos / 10000 ** (2 * i / 16)), abs_tol=1e-6)


def test_multihead_shapes():
    mha = MultiHeadAttention(d_model=32, n_heads=4, dropout=0.0)
    x = torch.randn(2, 7, 32)
    assert mha(x, x, x).shape == (2, 7, 32)


def test_causal_mask_blocks_the_future():
    tgt = torch.tensor([[2, 5, 6, 0]])                    # last token is padding
    m = make_tgt_mask(tgt, pad_id=0)[0, 0]
    assert m[0].tolist() == [True, False, False, False]   # position 0 sees only itself
    assert m[2].tolist() == [True, True, True, False]
    assert not m[:, 3].any()                              # nobody attends to padding


def test_decoder_output_does_not_depend_on_future_tokens():
    torch.manual_seed(0)
    model = Transformer(vocab_size=30, d_model=32, n_heads=4, n_layers=2, d_ff=64, dropout=0.0).eval()
    src = torch.tensor([[5, 6, 7, 3]])
    a = model(src, torch.tensor([[2, 8, 9, 10]]))
    b = model(src, torch.tensor([[2, 8, 9, 20]]))          # change only the last token
    assert torch.allclose(a[0, :3], b[0, :3], atol=1e-5)   # earlier predictions unchanged


def test_padding_in_source_is_ignored():
    torch.manual_seed(0)
    model = Transformer(vocab_size=30, d_model=32, n_heads=4, n_layers=2, d_ff=64, dropout=0.0).eval()
    tgt = torch.tensor([[2, 8, 9]])
    a = model(torch.tensor([[5, 6, 3]]), tgt)
    b = model(torch.tensor([[5, 6, 3, 0, 0]]), tgt)
    assert torch.allclose(a, b, atol=1e-5)
    assert make_src_mask(torch.tensor([[5, 0]]), 0).shape == (1, 1, 1, 2)


def test_weight_tying():
    model = Transformer(vocab_size=30, d_model=32, n_heads=4, n_layers=1, d_ff=64)
    assert model.generator.weight is model.embed.weight


def test_can_overfit_one_batch():
    """If the model can't memorise 4 sentences, something is broken."""
    torch.manual_seed(0)
    model = Transformer(vocab_size=20, d_model=32, n_heads=4, n_layers=2, d_ff=64, dropout=0.0)
    src = torch.randint(4, 20, (4, 6))
    tgt = torch.cat([torch.full((4, 1), 2), src.flip(1), torch.full((4, 1), 3)], dim=1)
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    loss_fn = torch.nn.CrossEntropyLoss(ignore_index=0)
    for _ in range(200):
        logits = model(src, tgt[:, :-1])
        loss = loss_fn(logits.reshape(-1, 20), tgt[:, 1:].reshape(-1))
        opt.zero_grad(); loss.backward(); opt.step()
    assert loss.item() < 0.05
