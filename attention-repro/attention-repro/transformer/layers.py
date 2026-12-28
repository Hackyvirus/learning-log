"""Encoder and decoder layers (paper Sections 3.1 and 3.3).

Every sub-layer: output = LayerNorm(x + Dropout(Sublayer(x)))   ("post-norm", as in the paper)
"""
import torch.nn as nn

from .attention import MultiHeadAttention


class PositionwiseFeedForward(nn.Module):
    """FFN(x) = max(0, x W1 + b1) W2 + b2, applied to each position separately (Section 3.3)."""

    def __init__(self, d_model, d_ff, dropout=0.1):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(d_model, d_ff),   # 512 -> 2048 in the paper
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(d_ff, d_model),   # 2048 -> 512
        )

    def forward(self, x):
        return self.net(x)


class SublayerConnection(nn.Module):
    """Residual connection + dropout + layer normalisation around any sub-layer."""

    def __init__(self, d_model, dropout):
        super().__init__()
        self.norm = nn.LayerNorm(d_model)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x, sublayer):
        return self.norm(x + self.dropout(sublayer(x)))


class EncoderLayer(nn.Module):
    """Sub-layer 1: multi-head self-attention.  Sub-layer 2: feed-forward."""

    def __init__(self, d_model, n_heads, d_ff, dropout, scale_attention=True):
        super().__init__()
        self.self_attn = MultiHeadAttention(d_model, n_heads, dropout, scale_attention)
        self.ffn = PositionwiseFeedForward(d_model, d_ff, dropout)
        self.sub1 = SublayerConnection(d_model, dropout)
        self.sub2 = SublayerConnection(d_model, dropout)

    def forward(self, x, src_mask):
        x = self.sub1(x, lambda y: self.self_attn(y, y, y, src_mask))
        return self.sub2(x, self.ffn)


class DecoderLayer(nn.Module):
    """Sub-layer 1: masked self-attention.  2: encoder-decoder attention.  3: feed-forward."""

    def __init__(self, d_model, n_heads, d_ff, dropout, scale_attention=True):
        super().__init__()
        self.self_attn = MultiHeadAttention(d_model, n_heads, dropout, scale_attention)
        self.cross_attn = MultiHeadAttention(d_model, n_heads, dropout, scale_attention)
        self.ffn = PositionwiseFeedForward(d_model, d_ff, dropout)
        self.sub1 = SublayerConnection(d_model, dropout)
        self.sub2 = SublayerConnection(d_model, dropout)
        self.sub3 = SublayerConnection(d_model, dropout)

    def forward(self, x, memory, src_mask, tgt_mask):
        x = self.sub1(x, lambda y: self.self_attn(y, y, y, tgt_mask))             # can't see the future
        x = self.sub2(x, lambda y: self.cross_attn(y, memory, memory, src_mask))  # Q from decoder, K,V from encoder
        return self.sub3(x, self.ffn)
