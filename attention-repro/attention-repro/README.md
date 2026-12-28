# Reproducing "Attention Is All You Need" (Vaswani et al., 2017) — English → Marathi

A Transformer written from basic PyTorch operations (no `nn.Transformer`), trained on
English→Marathi on one laptop GPU (RTX 4050, 6 GB), with a small-scale version of the paper's
Table 3 ablations.

Paper: https://arxiv.org/abs/1706.03762

## What maps to which part of the paper

| Paper | File |
|---|---|
| 3.2.1 Scaled dot-product attention | `transformer/attention.py` → `scaled_dot_product_attention` |
| 3.2.2 Multi-head attention | `transformer/attention.py` → `MultiHeadAttention` |
| 3.1 Encoder/decoder stacks, residual + LayerNorm | `transformer/layers.py` |
| 3.3 Position-wise feed-forward | `transformer/layers.py` → `PositionwiseFeedForward` |
| 3.4 Embeddings × √d_model, shared weights | `transformer/model.py` |
| 3.5 Sinusoidal (and learned) positional encoding | `transformer/positional.py` |
| 5.1 Shared BPE vocabulary, length-bucketed batches | `data.py` |
| 5.3 Adam (0.9, 0.98, 1e-9) + warm-up schedule (eq. 3) | `train.py` → `noam_lr` |
| 5.4 Dropout 0.1, label smoothing 0.1 | `config.py`, `train.py` |
| 6.1 Checkpoint averaging, beam search (beam 4, α 0.6) | `train.py`, `translate.py` |
| Table 3 ablations | `run_ablations.py` |

## What is scaled down (and why)

| | Paper (base) | This reproduction |
|---|---|---|
| Data | WMT14 EN-DE, 4.5M pairs | Tatoeba EN-MR, about 45k pairs |
| Layers / d_model / heads / d_ff | 6 / 512 / 8 / 2048 | 3 / 256 / 8 / 1024 |
| Vocabulary | about 37k shared BPE | 8k shared BPE |
| Hardware / time | 8 × P100, 12 hours | 1 × RTX 4050 laptop, minutes |

Everything else (architecture, optimiser, schedule, regularisation, decoding) follows the paper.

## Setup (WSL Ubuntu)

```bash
cd ~/projects
# put this folder here, then:
cd attention-repro
python3 -m venv .venv && source .venv/bin/activate
# PyTorch with CUDA: copy the Linux + Pip + CUDA command from https://pytorch.org/get-started/locally
pip install torch --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

Data (not included in this repo, licence CC-BY 2.0 FR):

```bash
mkdir -p data/raw && cd data/raw
wget https://www.manythings.org/anki/mar-eng.zip && unzip mar-eng.zip && cd ../..
# you should now have data/raw/mar.txt
```

Sentence pairs from www.manythings.org/anki and tatoeba.org.

## Today's run plan

| Step | Command | What to check |
|---|---|---|
| 1. Tests | `python -m pytest -q tests` | 9 passed |
| 2. Sanity task | `python toy_reverse.py` | accuracy climbs to about 95–100% |
| 3. Quick real run | `python train.py --name smoke --epochs 2` | loss goes down, a TEST line is printed |
| 4. Base model | `python train.py` | val loss falls for most epochs; note the TEST BLEU and chrF |
| 5. Try it | `python evaluate.py --sentence "Where is the station?"` | a Marathi sentence |
| 6. Ablations | `python run_ablations.py` | `results/ablations.csv` |
| 7. Figures | `python plots.py --sentence "I am going to the market."` | `results/figures/*.png` |

Each epoch prints its time in seconds, so after the first 2 epochs you can estimate how long
the full runs will take. If you are short of time, run `python run_ablations.py --epochs 15`.
Finished runs are skipped, so you can stop and restart.

If you get `CUDA out of memory`, use `--batch_size 64` (or `--set batch_size=64` for the ablations).

## Results (fill in after running)

| Run | What changed | Val perplexity | BLEU (beam) | chrF (beam) |
|---|---|---|---|---|
| base | — | | | |
| heads1 | 1 head (Table 3 A) | | | |
| heads4 | 4 heads (A) | | | |
| heads16 | 16 heads, d_k = 16 (A) | | | |
| no_scaling | no 1/√d_k (3.2.1) | | | |
| learned_pos | learned positions (E) | | | |
| no_label_smooth | no label smoothing (D) | | | |
| no_dropout | no dropout (D) | | | |
| smaller_model | d_model 128 (C) | | | |

Questions to answer in the write-up:

1. Does one head do worse than 8, like in the paper?
2. Does removing √d_k scaling hurt at d_k = 32, or does it only matter for larger d_k?
3. Are learned and sinusoidal positions really "nearly identical"?
4. Label smoothing: does it hurt perplexity but help BLEU, like the paper says?
5. How does beam search compare with greedy?
6. What do the cross-attention heatmaps show about word order (English SVO vs Marathi SOV)?

## Notes on evaluation

- BLEU is the paper's metric (sacreBLEU, default tokenisation). chrF works on characters and
  is fairer for Marathi, where one word can carry many endings.
- The test set is split by unique English sentence, so the same English sentence never appears
  in both training and test.
- Results on 45k short Tatoeba sentences are not comparable with the paper's WMT numbers.
