"""Attention (paper Section 3.2).

3.2.1  Scaled dot-product attention:  Attention(Q, K, V) = softmax(Q K^T / sqrt(d_k)) V
3.2.2  Multi-head attention:          MultiHead(Q, K, V) = Concat(head_1..head_h) W^O
"""
import math

import torch
import torch.nn as nn


def scaled_dot_product_attention(q, k, v, mask=None, scale=True, dropout=None):
    """
    q: (batch, heads, len_q, d_k)
    k: (batch, heads, len_k, d_k)
    v: (batch, heads, len_k, d_v)
    mask: boolean, broadcastable to (batch, heads, len_q, len_k). True = "may attend".
    scale: divide scores by sqrt(d_k) (the paper does; switching it off is an ablation).
    Returns (output, attention_weights).
    """
    d_k = q.size(-1)
    scores = q @ k.transpose(-2, -1)                       # (a) one score per query/key pair
    if scale:
        scores = scores / math.sqrt(d_k)                   # (b) keep scores in a sensible range
    if mask is not None:
        # blocked positions get the most negative number -> weight ~0 after softmax
        scores = scores.masked_fill(~mask, torch.finfo(scores.dtype).min)
    weights = torch.softmax(scores, dim=-1)                # (c) each row sums to 1
    if dropout is not None:
        weights = dropout(weights)                         # attention dropout
    return weights @ v, weights                            # (d) weighted mix of the values


class MultiHeadAttention(nn.Module):
    """h parallel heads, each working in d_k = d_model / h dimensions (Section 3.2.2)."""

    def __init__(self, d_model, n_heads, dropout=0.1, scale=True):
        super().__init__()
        assert d_model % n_heads == 0, "d_model must be divisible by n_heads"
        self.d_model, self.n_heads, self.d_k = d_model, n_heads, d_model // n_heads
        self.scale = scale
        # One big matrix per role = all heads' W_i^Q (or K, V) side by side
        self.w_q = nn.Linear(d_model, d_model)
        self.w_k = nn.Linear(d_model, d_model)
        self.w_v = nn.Linear(d_model, d_model)
        self.w_o = nn.Linear(d_model, d_model)             # W^O mixes the concatenated heads
        self.dropout = nn.Dropout(dropout)
        self.store_attention = False                       # switch on to keep weights for plots
        self.last_attention = None

    def _split_heads(self, x):
        # (batch, len, d_model) -> (batch, heads, len, d_k)
        b, n, _ = x.shape
        return x.view(b, n, self.n_heads, self.d_k).transpose(1, 2)

    def forward(self, query, key, value, mask=None):
        q = self._split_heads(self.w_q(query))
        k = self._split_heads(self.w_k(key))
        v = self._split_heads(self.w_v(value))
        out, weights = scaled_dot_product_attention(q, k, v, mask, self.scale, self.dropout)
        if self.store_attention:
            self.last_attention = weights.detach().cpu()
        # (batch, heads, len, d_k) -> (batch, len, d_model): concatenate the heads
        b, _, n, _ = out.shape
        out = out.transpose(1, 2).contiguous().view(b, n, self.d_model)
        return self.w_o(out)
