"""Small-scale version of the paper's Table 3: change ONE thing at a time from the base model.

    python run_ablations.py                 # all runs
    python run_ablations.py --epochs 15     # faster, for a first look
    python run_ablations.py --only base heads1

Results are collected into results/ablations.csv (one row per run).
"""
import argparse
import json
from pathlib import Path

import pandas as pd

from dataclasses import fields

from config import Config
from train import main as train_main

# name -> settings that differ from the base model, and which row of the paper's Table 3 it mirrors
RUNS = {
    "base":             ({}, "base model"),
    "heads1":           ({"n_heads": 1}, "Table 3 (A): one head"),
    "heads4":           ({"n_heads": 4}, "Table 3 (A): fewer heads"),
    "heads16":          ({"n_heads": 16}, "Table 3 (A): more heads, smaller d_k"),
    "no_scaling":       ({"scale_attention": False}, "Section 3.2.1: no 1/sqrt(d_k)"),
    "learned_pos":      ({"pos_encoding": "learned"}, "Table 3 (E): learned positions"),
    "no_label_smooth":  ({"label_smoothing": 0.0}, "Table 3 (D): no label smoothing"),
    "no_dropout":       ({"dropout": 0.0}, "Table 3 (D): no dropout"),
    "smaller_model":    ({"d_model": 128, "d_ff": 512}, "Table 3 (C): smaller model"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=None, help="override epochs for every run")
    ap.add_argument("--only", nargs="*", default=None, help="run only these names")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE",
                    help="change a setting for every run, e.g. --set batch_size=64")
    args = ap.parse_args()
    types = {f.name: f.type for f in fields(Config)}
    common = {}
    for item in args.set:
        key, value = item.split("=", 1)
        kind = types[key]
        common[key] = value.lower() in ("1", "true", "yes") if kind is bool else kind(value)

    rows = []
    for name, (overrides, description) in RUNS.items():
        if args.only and name not in args.only:
            continue
        metrics_file = Path("results") / name / "metrics.json"
        if metrics_file.exists():
            print(f"skipping {name} (already done - delete results/{name} to rerun)")
            metrics = json.loads(metrics_file.read_text())
        else:
            settings = {**common, "name": name, **overrides}
            if args.epochs:
                settings["epochs"] = args.epochs
            metrics = train_main(Config(**settings))
        rows.append({"run": name, "what_changed": description, **metrics})
        table = pd.DataFrame(rows)
        table.to_csv("results/ablations.csv", index=False)

    cols = ["run", "what_changed", "parameters", "val_ppl_averaged", "greedy_bleu", "beam_bleu", "beam_chrf", "train_minutes"]
    print(pd.DataFrame(rows)[cols].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
