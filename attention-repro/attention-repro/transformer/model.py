"""The full Transformer (paper Section 3, Figure 1).

Embeddings (Section 3.4): one shared table for source tokens, target tokens and the
pre-softmax output layer ("weight tying"), multiplied by sqrt(d_model).
"""
import math

import torch
import torch.nn as nn

from .layers import DecoderLayer, EncoderLayer
from .positional import LearnedPositionalEncoding, SinusoidalPositionalEncoding


def make_src_mask(src, pad_id):
    """(batch, src_len) -> (batch, 1, 1, src_len): True where the token is not padding."""
    return (src != pad_id).unsqueeze(1).unsqueeze(2)


def make_tgt_mask(tgt, pad_id):
    """(batch, tgt_len) -> (batch, 1, tgt_len, tgt_len): no padding AND no looking ahead."""
    n = tgt.size(1)
    pad = (tgt != pad_id).unsqueeze(1).unsqueeze(2)                              # (b, 1, 1, n)
    causal = torch.tril(torch.ones(n, n, dtype=torch.bool, device=tgt.device))   # lower triangle
    return pad & causal


class Transformer(nn.Module):
    def __init__(self, vocab_size, d_model=512, n_heads=8, n_layers=6, d_ff=2048,
                 dropout=0.1, max_len=512, pad_id=0, scale_attention=True,
                 pos_encoding="sinusoidal", tie_weights=True):
        super().__init__()
        self.d_model, self.pad_id = d_model, pad_id
        self.embed = nn.Embedding(vocab_size, d_model, padding_idx=pad_id)
        pe_class = SinusoidalPositionalEncoding if pos_encoding == "sinusoidal" else LearnedPositionalEncoding
        self.pos = pe_class(d_model, max_len)
        self.emb_dropout = nn.Dropout(dropout)   # dropout on embeddings + positions (Section 5.4)
        self.encoder = nn.ModuleList(
            [EncoderLayer(d_model, n_heads, d_ff, dropout, scale_attention) for _ in range(n_layers)])
        self.decoder = nn.ModuleList(
            [DecoderLayer(d_model, n_heads, d_ff, dropout, scale_attention) for _ in range(n_layers)])
        self.generator = nn.Linear(d_model, vocab_size, bias=False)
        if tie_weights:
            self.generator.weight = self.embed.weight   # weight tying (Section 3.4)
        self._init_weights()

    def _init_weights(self):
        # Xavier/Glorot initialisation, as in tensor2tensor and the Annotated Transformer
        for p in self.parameters():
            if p.dim() > 1:
                nn.init.xavier_uniform_(p)

    def _embed(self, tokens):
        return self.emb_dropout(self.pos(self.embed(tokens) * math.sqrt(self.d_model)))

    def encode(self, src, src_mask):
        x = self._embed(src)
        for layer in self.encoder:
            x = layer(x, src_mask)
        return x                                         # "memory" = z in the paper

    def decode(self, tgt, memory, src_mask, tgt_mask):
        x = self._embed(tgt)
        for layer in self.decoder:
            x = layer(x, memory, src_mask, tgt_mask)
        return self.generator(x)                         # logits; softmax is inside the loss

    def forward(self, src, tgt_in):
        src_mask = make_src_mask(src, self.pad_id)
        tgt_mask = make_tgt_mask(tgt_in, self.pad_id)
        memory = self.encode(src, src_mask)
        return self.decode(tgt_in, memory, src_mask, tgt_mask)

    def store_attention(self, on=True):
        for m in self.modules():
            if hasattr(m, "store_attention") and not callable(m.store_attention):
                m.store_attention = on


def count_parameters(model):
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
