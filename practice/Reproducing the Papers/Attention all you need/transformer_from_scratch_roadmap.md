# Transformer From Scratch: Implementation Roadmap

## Goal

Reproduce the original **Attention Is All You Need (2017)** Transformer architecture from the ground up.

The aim is to understand each component, implement it, test it independently, and then combine the components into a complete encoder-decoder Transformer.

## Recommended implementation order

1. Data preparation
2. Mathematical building blocks
3. Embeddings and positional encoding
4. Attention mechanism
5. Neural-network components
6. Encoder
7. Decoder
8. Training and inference

---

## Phase 1: Data preparation

Start by preparing the data that will enter the model.

| Order | Component | Purpose |
|---|---|---|
| 1 | `train_test_split()` | Separate training and testing data |
| 2 | Tokenizer | Convert sentences into tokens |
| 3 | Vocabulary | Map tokens to integer IDs |
| 4 | Special tokens | Handle PAD, UNK, BOS and EOS |
| 5 | Padding | Make sequences equal in length within a batch |
| 6 | Batching | Group sequences for model processing |

Example:

```text
Input:
"I love machine learning"

Tokens:
["I", "love", "machine", "learning"]

Token IDs:
[4, 12, 25, 31]
```

For translation, prepare source and target sequences separately.

**Phase 1 completion goal:** Given a small dataset, produce batches of padded source and target token IDs.

## Phase 2: Mathematical building blocks

Implement and test the numerical operations required by the Transformer.

| Component | What to understand |
|---|---|
| Matrix multiplication | Combining matrices |
| Transpose | Swapping matrix dimensions |
| Dot product | Computing similarity scores |
| Softmax | Converting scores into probabilities |
| Masking | Blocking selected positions |
| Layer normalization | Normalizing activations |
| ReLU | Applying a non-linear activation |

Use NumPy for these implementations. Test each operation with small numerical examples and verify the output shapes.

**Phase 2 completion goal:** Be able to perform the basic matrix and numerical operations needed to construct attention and neural-network layers.

## Phase 3: Embeddings and positional encoding

### 3.1 Word embeddings

Convert each token ID into a dense vector using an embedding matrix.

For example:

```text
Token ID:
4

Embedding:
[0.2, 0.5, 0.1, 0.8]
```

The embedding matrix contains learnable parameters.

### 3.2 Positional encoding

Self-attention does not inherently represent the order of tokens. Add positional information to the token embeddings.

For the sinusoidal positional encoding used in the original paper:

\[
PE(pos,2i)=\sin\left(\frac{pos}{10000^{2i/d_{model}}}\right)
\]

\[
PE(pos,2i+1)=\cos\left(\frac{pos}{10000^{2i/d_{model}}}\right)
\]

### 3.3 Combine them

\[
Input=Embedding+PositionalEncoding
\]

**Phase 3 completion goal:** Convert a tokenised sentence into a matrix of position-aware vectors.

## Phase 4: Attention mechanism

Implement scaled dot-product attention before multi-head attention.

Recommended order:

1. Query, Key and Value projections
2. Query-Key matrix multiplication
3. Scaling by \(\sqrt{d_k}\)
4. Softmax
5. Multiplication by Value
6. Attention masking
7. Multi-head attention
8. Concatenation of heads
9. Final linear projection

The central equation is:

\[
Attention(Q,K,V)=softmax\left(\frac{QK^T}{\sqrt{d_k}}\right)V
\]

Start with a small, manually calculated single-head example. Check every intermediate matrix and its dimensions before moving to multi-head attention.

**Phase 4 completion goal:** Implement and test single-head and multi-head attention, including the relevant masks.

## Phase 5: Neural-network components

Implement the layers used inside Transformer blocks.

| Component | Purpose |
|---|---|
| Linear layer | Learnable matrix transformation |
| ReLU | Non-linear activation |
| Feed-forward network | Processes each position independently |
| Residual connection | Adds the original input to a sublayer output |
| Layer normalization | Normalizes activations |
| Dropout | Regularisation during training |

The original Transformer feed-forward network is:

\[
FFN(x)=\max(0,xW_1+b_1)W_2+b_2
\]

**Phase 5 completion goal:** Implement the feed-forward network and the supporting layers, and verify their output shapes and numerical behaviour.

## Phase 6: Build the encoder

Combine the components developed so far.

```text
Encoder
│
├── Input Embedding
├── Positional Encoding
│
└── Encoder Layer (repeat N times)
    ├── Multi-Head Self-Attention
    ├── Residual Connection
    ├── Layer Normalization
    ├── Feed-Forward Network
    ├── Residual Connection
    └── Layer Normalization
```

Follow the original paper's sublayer ordering and residual/normalization details.

**Phase 6 completion goal:** Pass a batch of source sequences through the encoder and obtain contextual representations.

## Phase 7: Build the decoder

The decoder combines masked self-attention, encoder-decoder attention and a feed-forward network.

```text
Decoder
│
├── Target Embedding
├── Positional Encoding
│
└── Decoder Layer (repeat N times)
    ├── Masked Multi-Head Self-Attention
    ├── Residual Connection
    ├── Layer Normalization
    ├── Encoder-Decoder Cross-Attention
    ├── Residual Connection
    ├── Layer Normalization
    ├── Feed-Forward Network
    ├── Residual Connection
    └── Layer Normalization
```

Two attention mechanisms are important:

- **Masked self-attention:** prevents a target position from attending to future target positions.
- **Encoder-decoder cross-attention:** uses decoder representations as queries and encoder outputs as keys and values.

After the decoder layers, implement the output projection to vocabulary scores.

**Phase 7 completion goal:** Pass target inputs and encoder outputs through the decoder and produce vocabulary logits for each target position.

## Phase 8: Training and inference

Once the complete architecture works, implement the training pipeline.

- Cross-entropy loss
- Backpropagation
- Adam optimiser
- Learning-rate warm-up schedule
- Padding masks
- Training loop
- Validation
- Greedy decoding
- Evaluation

Then add the relevant original-paper details, including label smoothing and the learning-rate schedule.

**Phase 8 completion goal:** Train the Transformer on a small sequence-to-sequence dataset and test its generation behaviour.

---

## Suggested project structure

```text
transformer_from_scratch/
│
├── data/
│   ├── split.py
│   ├── tokenizer.py
│   ├── vocabulary.py
│   ├── padding.py
│   └── batching.py
│
├── operations/
│   ├── matrix.py
│   ├── softmax.py
│   ├── masking.py
│   └── normalization.py
│
├── layers/
│   ├── embedding.py
│   ├── positional_encoding.py
│   ├── linear.py
│   ├── attention.py
│   └── feed_forward.py
│
├── models/
│   ├── encoder.py
│   ├── decoder.py
│   └── transformer.py
│
├── training/
│   ├── loss.py
│   ├── optimizer.py
│   └── trainer.py
│
└── main.py
```

This is a suggested structure. It is fine to begin with fewer files and split them as the project grows.

## Implementation rules

1. **Test components independently.** Before combining components, test each one with small inputs and known expected outputs.
2. **Check tensor shapes.** Write down the expected dimensions at every stage, especially in attention.
3. **Understand gradients.** A forward pass is not enough to train the model. Every learnable parameter needs a correct gradient.
4. **Keep the original paper as the reference.** Avoid accidentally mixing in later Transformer variants.
5. **Build incrementally.** Make one component work before starting the next.

## Choose an automatic-differentiation approach

There are two reasonable routes:

### Option A: Pure NumPy

Implement forward propagation, backpropagation and gradient calculations yourself.

- Best for learning how neural-network training works internally.
- Requires substantially more implementation and debugging.
- NumPy does not provide automatic differentiation.

### Option B: NumPy components with PyTorch autograd

Implement the architecture and operations yourself, while using PyTorch's automatic differentiation to calculate gradients.

- Lets you focus on the Transformer architecture first.
- Avoids writing a complete automatic-differentiation engine at the beginning.
- Does not mean using prebuilt Transformer or attention layers.

**Suggested learning route:** If the main goal is to understand the Transformer architecture, Option B is a practical first milestone. You can later implement a small automatic-differentiation engine as a separate learning project.

---

## Immediate checklist: Phase 1

- [ ] Implement `train_test_split()` using NumPy and Pandas.
- [ ] Implement a tokenizer.
- [ ] Build a vocabulary with token-to-ID and ID-to-token mappings.
- [ ] Implement padding.
- [ ] Implement batching.
- [ ] Test the complete data pipeline with a small dataset.

## Completion principle

Do not move to the next phase just because the code runs. Move on when you can explain what the component does, verify its output with a small example, and explain the dimensions of its inputs and outputs.
