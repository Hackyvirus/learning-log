"""All settings in one place. Every field can be overridden from the command line:
    python train.py --name heads1 --n_heads 1
"""
import argparse
from dataclasses import asdict, dataclass, fields


@dataclass
class Config:
    # run
    name: str = "base"
    seed: int = 42
    # data
    data_file: str = "data/raw/mar.txt"        # from manythings.org/anki/mar-eng.zip
    max_words: int = 20                        # drop longer sentences (keeps it fast)
    vocab_size: int = 8000                     # shared BPE vocabulary (paper: ~37,000 for EN-DE)
    val_size: int = 2000
    test_size: int = 2000
    # model (paper base: 6 layers, d_model 512, 8 heads, d_ff 2048)
    n_layers: int = 3
    d_model: int = 256
    n_heads: int = 8
    d_ff: int = 1024
    dropout: float = 0.1
    max_len: int = 128
    scale_attention: bool = True               # divide by sqrt(d_k)
    pos_encoding: str = "sinusoidal"           # or "learned"
    tie_weights: bool = True
    # training (paper Section 5)
    epochs: int = 30
    batch_size: int = 128                      # sentence pairs per batch
    warmup_steps: int = 4000                   # paper: 4000 -> peak learning rate about 0.001 here
    lr_factor: float = 1.0
    label_smoothing: float = 0.1
    grad_clip: float = 1.0
    average_last: int = 5                      # checkpoint averaging (paper: last 5 for base)
    amp: bool = True                           # mixed precision on GPU
    # decoding (paper Section 6.1: beam 4, length penalty 0.6)
    beam_size: int = 4
    length_penalty: float = 0.6
    max_decode_extra: int = 20                 # output length <= input length + this


def _parse_bool(s):
    return str(s).lower() in ("1", "true", "yes", "y")


def get_config(argv=None):
    parser = argparse.ArgumentParser()
    for f in fields(Config):
        kind = _parse_bool if f.type in (bool, "bool") else (f.type if isinstance(f.type, type) else eval(f.type))
        parser.add_argument(f"--{f.name}", type=kind, default=f.default)
    return Config(**vars(parser.parse_args(argv)))


def to_dict(cfg):
    return asdict(cfg)
