"""Positional encodings (paper Section 3.5).

PE(pos, 2i)   = sin(pos / 10000^(2i/d_model))
PE(pos, 2i+1) = cos(pos / 10000^(2i/d_model))

The paper also tried learned position embeddings and got nearly identical results
(Table 3, row E) - LearnedPositionalEncoding lets us repeat that ablation.
"""
import math

import torch
import torch.nn as nn


def sinusoidal_table(max_len, d_model):
    pos = torch.arange(max_len).unsqueeze(1)                               # (max_len, 1)
    div = torch.exp(torch.arange(0, d_model, 2) * (-math.log(10000.0) / d_model))  # 1/10000^(2i/d)
    pe = torch.zeros(max_len, d_model)
    pe[:, 0::2] = torch.sin(pos * div)                                     # even dimensions
    pe[:, 1::2] = torch.cos(pos * div)                                     # odd dimensions
    return pe


class SinusoidalPositionalEncoding(nn.Module):
    def __init__(self, d_model, max_len=512):
        super().__init__()
        # register_buffer: saved with the model and moved to the GPU, but not trained
        self.register_buffer("pe", sinusoidal_table(max_len, d_model), persistent=False)

    def forward(self, x):                      # x: (batch, len, d_model)
        return x + self.pe[: x.size(1)]


class LearnedPositionalEncoding(nn.Module):
    def __init__(self, d_model, max_len=512):
        super().__init__()
        self.pe = nn.Embedding(max_len, d_model)

    def forward(self, x):
        positions = torch.arange(x.size(1), device=x.device)
        return x + self.pe(positions)
