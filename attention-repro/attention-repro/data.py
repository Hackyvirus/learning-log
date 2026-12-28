"""Data: load English-Marathi pairs with pandas, split, learn a shared BPE vocabulary, batch.

Paper Section 5.1: sentences encoded with byte-pair encoding and a shared source-target
vocabulary; batches grouped by similar sentence length.
"""
import random
from pathlib import Path

import pandas as pd
import sentencepiece as spm
import torch

PAD, UNK, BOS, EOS = 0, 1, 2, 3


def load_pairs(path, max_words=20):
    """mar.txt has 3 tab-separated columns: English, Marathi, attribution (not needed here)."""
    df = pd.read_csv(path, sep="\t", header=None, names=["en", "mr", "attribution"],
                     quoting=3, on_bad_lines="skip", dtype=str)
    df = df[["en", "mr"]].dropna()
    df["en"], df["mr"] = df["en"].str.strip(), df["mr"].str.strip()
    df = df[(df["en"] != "") & (df["mr"] != "")]
    df = df[(df["en"].str.split().str.len() <= max_words) & (df["mr"].str.split().str.len() <= max_words)]
    return df.drop_duplicates().reset_index(drop=True)


def split_by_source(df, val_size, test_size, seed):
    """Split by unique English sentence, so the same English sentence (with a different
    Marathi translation) can't appear in both train and test - that would inflate BLEU."""
    sources = df["en"].unique().tolist()
    random.Random(seed).shuffle(sources)
    test_src, val_src, n = set(), set(), 0
    counts = df["en"].value_counts()
    for s in sources:                         # fill test, then val, by number of pairs
        if n < test_size:
            test_src.add(s); n += counts[s]
        elif n < test_size + val_size:
            val_src.add(s); n += counts[s]
        else:
            break
    test = df[df["en"].isin(test_src)]
    val = df[df["en"].isin(val_src)]
    train = df[~df["en"].isin(test_src | val_src)]
    return train.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True)


def train_bpe(train_df, model_prefix, vocab_size):
    text_file = Path(f"{model_prefix}_corpus.txt")
    with open(text_file, "w", encoding="utf-8") as f:
        for s in pd.concat([train_df["en"], train_df["mr"]]):
            f.write(s + "\n")
    spm.SentencePieceTrainer.train(
        input=str(text_file), model_prefix=str(model_prefix), vocab_size=vocab_size,
        model_type="bpe", character_coverage=1.0,            # keep every Devanagari character
        pad_id=PAD, unk_id=UNK, bos_id=BOS, eos_id=EOS, minloglevel=2,
    )
    text_file.unlink()
    return load_bpe(model_prefix)


def load_bpe(model_prefix):
    return spm.SentencePieceProcessor(model_file=f"{model_prefix}.model")


def encode_df(df, sp, max_len):
    pairs = []
    for en, mr in zip(df["en"], df["mr"]):
        src = sp.encode(en)[: max_len - 1] + [EOS]
        tgt = [BOS] + sp.encode(mr)[: max_len - 2] + [EOS]
        pairs.append((src, tgt))
    return pairs


def make_batches(pairs, batch_size, shuffle, seed=0):
    """Group sentences of similar length (less padding = faster), then shuffle batch order."""
    order = sorted(range(len(pairs)), key=lambda i: (len(pairs[i][0]), len(pairs[i][1])))
    batches = [order[i:i + batch_size] for i in range(0, len(order), batch_size)]
    if shuffle:
        random.Random(seed).shuffle(batches)
    return batches


def collate(pairs, idx, device):
    src = [torch.tensor(pairs[i][0]) for i in idx]
    tgt = [torch.tensor(pairs[i][1]) for i in idx]
    src = torch.nn.utils.rnn.pad_sequence(src, batch_first=True, padding_value=PAD).to(device)
    tgt = torch.nn.utils.rnn.pad_sequence(tgt, batch_first=True, padding_value=PAD).to(device)
    # teacher forcing: decoder input is the target shifted right; it must predict the next token
    return src, tgt[:, :-1], tgt[:, 1:]
