"""Figures for the README and blog post (saved in results/figures/).

    python plots.py                                    # all figures
    python plots.py --sentence "Where is the station?" # attention heatmap for your own sentence
"""
import argparse
import json
from pathlib import Path

import matplotlib
import matplotlib.font_manager
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402

from transformer import sinusoidal_table  # noqa: E402

FIG = Path("results/figures")

# Use a font that can draw Marathi (Devanagari) if one is installed
_available = {f.name for f in matplotlib.font_manager.fontManager.ttflist}
for _font in ("Nirmala UI", "Noto Sans Devanagari", "Lohit Devanagari", "Mangal"):
    if _font in _available:
        plt.rcParams["font.family"] = [_font, "DejaVu Sans"]
        break


def plot_positional_encoding():
    pe = sinusoidal_table(60, 128).numpy()
    fig, ax = plt.subplots(figsize=(9, 4))
    im = ax.imshow(pe, aspect="auto", cmap="RdBu")
    ax.set(xlabel="dimension", ylabel="position", title="Sinusoidal positional encoding (d_model = 128)")
    fig.colorbar(im)
    fig.savefig(FIG / "positional_encoding.png", dpi=150, bbox_inches="tight")


def plot_loss_curves():
    fig, ax = plt.subplots(figsize=(8, 5))
    for log in sorted(Path("results").glob("*/log.csv")):
        df = pd.read_csv(log)
        ax.plot(df["epoch"], df["val_loss"], label=log.parent.name)
    ax.set(xlabel="epoch", ylabel="validation loss (cross-entropy)", title="Validation loss per run")
    ax.grid(True, alpha=0.3); ax.legend(fontsize=8)
    fig.savefig(FIG / "val_loss_curves.png", dpi=150, bbox_inches="tight")


def plot_ablations():
    path = Path("results/ablations.csv")
    if not path.exists():
        return
    df = pd.read_csv(path).sort_values("beam_bleu")
    fig, ax = plt.subplots(figsize=(8, 5))
    colours = ["tab:orange" if r == "base" else "tab:blue" for r in df["run"]]
    ax.barh(df["run"], df["beam_bleu"], color=colours)
    for y, v in enumerate(df["beam_bleu"]):
        ax.text(v + 0.2, y, f"{v:.1f}", va="center", fontsize=9)
    ax.set(xlabel="test BLEU (beam search)", title="Ablations: English to Marathi (base in orange)")
    fig.savefig(FIG / "ablations_bleu.png", dpi=150, bbox_inches="tight")


def plot_attention(sentence, run="results/base"):
    from evaluate import load_run, translate_texts
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, sp, cfg = load_run(run, device)
    translation = translate_texts(model, sp, [sentence], device, "greedy", cfg)[0]
    src_ids = sp.encode(sentence) + [3]
    tgt_ids = [2] + sp.encode(translation)
    model.store_attention(True)
    with torch.no_grad():
        model(torch.tensor([src_ids], device=device), torch.tensor([tgt_ids], device=device))
    attn = model.decoder[-1].cross_attn.last_attention[0].mean(0).numpy()   # average over heads
    model.store_attention(False)
    fig, ax = plt.subplots(figsize=(1 + 0.5 * len(src_ids), 1 + 0.45 * len(tgt_ids)))
    ax.imshow(attn, cmap="viridis")
    ax.set_xticks(range(len(src_ids)), [sp.id_to_piece(i) for i in src_ids], rotation=60, fontsize=8)
    # row i = the decoder predicting output token i (the next word), so label rows with the prediction
    predicted = [sp.id_to_piece(i) for i in tgt_ids[1:]] + ["</s>"]
    ax.set_yticks(range(len(tgt_ids)), predicted, fontsize=8)
    ax.set(title="Cross-attention, last decoder layer (mean of heads)", xlabel="English (source)",
           ylabel="Marathi word being predicted")
    fig.savefig(FIG / "cross_attention.png", dpi=150, bbox_inches="tight")
    print(f"{sentence}  ->  {translation}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sentence", default="I am going to the market.")
    ap.add_argument("--run", default="results/base")
    args = ap.parse_args()
    FIG.mkdir(parents=True, exist_ok=True)
    plot_positional_encoding()
    plot_loss_curves()
    plot_ablations()
    if (Path(args.run) / "model.pt").exists():
        plot_attention(args.sentence, args.run)
    print(f"figures saved in {FIG}/")
