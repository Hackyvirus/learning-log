At the starting, There were some architecture like RNN, LSTM,Gated Recurrent Neural Network. They were state of the art architecture that time, But they had a problems of parallelization and very bad at long term memory about sequence.Other researchers tried clever math shortcuts to speed these older models up, which helped a bit—but because the models were still forced to read one word after another, the basic bottleneck never went away. This research paper is trying to solve the sequence modeling means predicting next word based on the previous words and transduction problems means converting one input into another form of output like voice into text or text into voice or english into other languages.

This paper is equal contribution of researcher at Google Brain and Google Research. One worked on replacement of RNNs with self attention block. some designed and implemented first transformer model. some proposed scaled dot product attention, parameter free position representation & multi head attention block and some implemented, tuned & evaluated countless model variants in original codebase & tensor2tensor. Here they proposed TRANSFORMER model, that removes reccurance part in RNN where it gets previos output into current input for attention. it now uses attention block that is capable of remembering input and output.

Other researchers also had the main goal of reducing slow, serial processing of inputs, which led to CNN-based architectures like Extended Neural GPU, ByteNet, and ConvS2S. These models process all input and output positions in parallel, rather than one by one. However, because they look at small groups of neighboring words at a time, the number of operations needed to connect two words grows the farther apart those words are—making it hard to link distant parts of a sentence. In the Transformer, connecting any two words takes a constant, tiny number of steps no matter how far apart they are. While averaging all the words together can slightly blur the details, we fix that problem using the Multi-Head Attention block.

`Self Attention` is mechanism in TRANSFORMER that helps to understand and relate different parts of the sequence for producing output (Representation). it helped in reading comprehensive text,summerization.

End to end memory networks based on recurrent attention mechanism means it used to loop over memory for output, but now transformer use self attention means relating each word with each other to give output.

most competitive sequence transduction model will have encoder and decoder architecture. Encoder converts input `X` into `Z` and decoder converts that `Z` into output `Y`. At encoder model reads all input parallel but at decoder it generates each word at time, if one generates it goes back and produces next word it is called as autoregressive model like RNNs is also autoregressive but with small hidden state, here we pass that new word but in RNN that passes to hidden memory.
![Transformer Architecture](Images/Transformer.png)


### Encoder
* The encoder can consist of any number of layers ($N$), and in the original paper there are **6 identical layers**.
* Each layer has **2 sub-layers**:
  1. **Multi-Head Self-Attention:** Helps the model understand the relationship between every word/token in the input. Its output is added back to its original input (residual connection) and passed through a **Layer Normalization** function.
  2. **Feed-Forward Network:** Processes each token independently. Its output is also added back to its input (the normalized output from sub-layer 1) and passed through **Layer Normalization** again.
* This final output becomes the input to the **next encoder layer**, repeating the process 6 times.

### Decoder 
The Decoder also consists of 6 identical layers, but each layer has 3 sub-layers instead of 2. First is a Masked Self-Attention layer that looks at the words generated so far while blocking future words so the model can't peek ahead during training. Second is a new Encoder–Decoder Attention sub-layer that pulls in the output Z from the Encoder to connect the input and output languages. Third is a standard Feed-Forward network. Just like in the Encoder, every sub-layer is wrapped in a residual connection followed by Layer Normalization


### Attention Block
My entire sequence of input word vectors X (where each word has length 512) is sent into 8 parallel heads at once, which together form the Multi-Head Attention block. Inside each head, every word vector is multiplied by that head's own learned weight matrices (\(W^Q, W^K, W^V\)) to convert it into smaller Q, K, and V matrices (with dimension 64 per word). Each head then runs Scaled Dot-Product Attention—comparing every word's Q against all words' K, scaling by \[\sqrt{d_{k}}\]⁠, applying softmax, and multiplying by V—to produce a 64-number output per word. Next, all 8 heads' outputs are concatenated (glued back together) into a single 512-number vector per word, and finally passed through one last learned Linear weight matrix (\[W^{O}\]⁠) to blend the insights from all 8 heads into the final output.


### Uses of attention 
1. Encoder Self-Attention: Q, K, and V all come from the previous Encoder layer. Every input word can look at every other input word across all 6 layers to build a deep understanding of the sentence.
2. Decoder Masked Self-Attention: Q, K, and V all come from the previous Decoder layer, except future positions are masked out so the model stays auto-regressive and cannot peek ahead.
3. Encoder–Decoder Attention (Cross-Attention): Q comes from the Decoder, while K and V come from the top of the Encoder—allowing every position in the Decoder to attend over all positions in the input sequence.

### Position wise Feed forward Network
Think of an Encoder layer like a study group reading the sentence "The bank was steep." First, during Self-Attention, the words talk to each other so "bank" sees "steep" and realizes it means a river bank rather than a money bank. Next, in the Position-wise Feed-Forward Network, every word goes to its own quiet desk to think alone—meaning each word is processed separately without looking at other words, yet identically using the exact same neural network rules. Inside this network, the word takes its 512-number summary, expands it onto a huge 2,048-number scratchpad to brainstorm deeper memorized facts (like water, dirt, and slopes), uses ReLU to erase irrelevant negative thoughts (like money or ATMs) to zero, and finally compresses the best notes back down to 512 numbers. While every word in Layer 1 shares that same thinking network, each of the 6 layers has its own separate network with different learned parameters—moving from basic grammar in Layer 1 to deep meaning in Layer 6—and "two convolutions with kernel size 1" is simply another technical way of saying the model scans and processes one word at a time.

### Embeddings & Softmax (Weight Tying)
* **Input/Output Embeddings:** Converts token IDs into vectors of size $d_{\text{model}} = 512$ using a learned lookup table (`vocab_size × 512`).
* **Output Prediction:** A linear layer projects the decoder's 512-dim output back to `vocab_size` scores, followed by **Softmax** to get next-token probabilities.
* **Weight Sharing (Weight Tying):** The Encoder embedding, Decoder embedding, and pre-softmax linear layer all share the **exact same weight matrix** (transposed at the output). This saves memory and improves training efficiency.
* **Scaling by $\sqrt{d_{\text{model}}}$:** In the embedding layers, weights are multiplied by $\sqrt{512} \approx 22.6$ so the small embedding values aren't drowned out when Positional Encodings (range $[-1, 1]$) are added to them.

### Why Self-Attention? (Table 1 Comparison)
*Variables: $n$ = sequence length, $d$ = embedding dimension (512), $k$ = CNN kernel size.*

| Layer Type | Complexity / Layer | Sequential Ops | Max Path Length |
| :--- | :--- | :--- | :--- |
| **Self-Attention** | $O(n^2 \cdot d)$ | $O(1)$ | $O(1)$ |
| **Recurrent (RNN)** | $O(n \cdot d^2)$ | $O(n)$ | $O(n)$ |
| **Convolutional (CNN)** | $O(k \cdot n \cdot d^2)$ | $O(1)$ | $O(\log_k(n))$ |
| **Self-Attention (restricted)** | $O(r \cdot n \cdot d)$ | $O(1)$ | $O(n/r)$ |

* **Faster Compute ($O(n^2 \cdot d)$ vs $O(n \cdot d^2)$):** Because typical sentence length $n$ is much smaller than $d=512$, Self-Attention does fewer total operations than RNNs.
* **Full Parallelism ($O(1)$ Sequential Ops):** Unlike RNNs ($O(n)$) which process word-by-word, Self-Attention processes all tokens simultaneously on GPUs.
* **Instant Long-Range Dependencies ($O(1)$ Path Length):** Any two words connect in a single step, avoiding the multi-hop signal loss of RNNs ($O(n)$) and stacked CNNs ($O(\log_k(n))$).

### Positional Encoding
* **Why needed:** Self-Attention has no recurrence or convolution, so it doesn't naturally know word order.
* **How it's applied:** A position vector of size $d_{\text{model}} = 512$ is **added directly** to each token's word embedding at the bottom of the Encoder and Decoder stacks.
* **Sinusoidal Formula:**
  * Even dimensions ($2i$): $PE_{(pos, 2i)} = \sin(pos / 10000^{2i/d_{\text{model}}})$
  * Odd dimensions ($2i+1$): $PE_{(pos, 2i+1)} = \cos(pos / 10000^{2i/d_{\text{model}}})$
* **Why Sine & Cosine?**
  1. Keeps values bounded between $[-1, 1]$ so they don't overwhelm word embeddings.
  2. Uses varying wave frequencies (fast to slow) so every position gets a unique fingerprint.
  3. Allows the model to learn relative positions easily ($PE_{pos+k}$ is a linear function of $PE_{pos}$) and extrapolate to longer sentences than seen during training.

### Why Self-Attention? (Comparing Self-Attention, RNNs, and CNNs)

To understand why the Transformer completely replaced Recurrent Neural Networks (RNNs) and Convolutional Neural Networks (CNNs), the authors compare all three architectures across three crucial factors: total computational cost per layer, how much can run in parallel, and how easily two distant words can connect. In an RNN, words are processed strictly one after another in a chain (`O(n)` sequential steps), meaning Word 20 must wait for Words 1 through 19 to finish before it can even be computed, which severely bottlenecks modern GPUs. Furthermore, for Word 1 to share information with Word 20 in an RNN, the signal has to pass through 19 intermediate steps (`O(n)` path length), causing early information to fade away over long sentences. CNNs fix the parallel bottleneck by scanning multiple windows at once (`O(1)` sequential operations), yet because each convolutional filter only looks at a small neighborhood of `k` adjacent words, you still have to stack multiple layers in a tree-like pyramid (`O(log_k(n))` path length) before the beginning and end of a sentence can interact.

Self-Attention solves all three problems simultaneously. First, because every word compares itself directly to every other word in a single matrix operation, all tokens are processed at the exact same time on a GPU (`O(1)` sequential operations), and any two words—no matter how far apart—connect in a single direct hop (`O(1)` maximum path length), making long-range grammar effortless to learn. Second, while Self-Attention compares `n × n` pairs of words across `d = 512` dimensions (`O(n² · d)` complexity), an RNN multiplies every word by a `512 × 512` matrix (`O(n · d²)` complexity). Because normal sentence lengths (`n`, typically 10 to 100 words) are much smaller than the model's hidden dimension (`d = 512`), Self-Attention actually performs fewer total math operations than an RNN—and for rare cases involving massive documents where `n > 512`, the authors note you can restrict attention to a local neighborhood of size `r` (`O(r · n · d)`) to keep it fast.

### Positional Encoding (Injecting Word Order)

Because the Transformer eliminates recurrence and convolutions so every word can run in parallel, it creates one major side effect: the model has no built-in sense of word order, meaning *"The dog bit the man"* and *"The man bit the dog"* would look identical without help. To fix this, the authors inject **Positional Encodings**—a unique 512-number position stamp—by adding them directly to each word's 512-number embedding right before entering the bottom of the Encoder and Decoder stacks. Instead of simply numbering words `1, 2, 3...` (which would grow arbitrarily large and drown out the word embeddings), the authors generate smooth values bounded strictly between `-1` and `+1` using alternating sine waves for even dimensions (`PE(pos, 2i) = sin(pos / 10000^(2i / d_model))`) and cosine waves for odd dimensions (`PE(pos, 2i+1) = cos(pos / 10000^(2i / d_model))`).

You can picture these 512 alternating waves like the hands of a clock: early dimensions wiggle rapidly from word to word like a second hand, while deeper dimensions oscillate slowly across long spans like an hour hand, giving every position (`pos`) a distinct mathematical fingerprint. Crucially, the authors chose sine and cosine functions specifically because of how they handle **relative positions**: thanks to basic trigonometric rotation identities, shifting forward by any fixed distance of `k` words (`PE(pos+k)`) is simply a fixed linear transformation of the current position (`PE(pos)`). This makes it effortless for Self-Attention heads to learn relative rules like *"pay attention to the word two steps behind me."* Even though the authors also tested learned position embeddings and achieved nearly identical translation accuracy, they ultimately chose this fixed sinusoidal formula because it allows the model to generalize and handle sentences even longer than anything it ever saw during training.

### Overall Summary of *"Attention Is All You Need"*

At a high level, *"Attention Is All You Need"* introduces the **Transformer**, the first sequence-to-sequence architecture to rely entirely on attention mechanisms without a single recurrent or convolutional layer. By pairing Multi-Head Self-Attention (where tokens communicate across the entire sequence in parallel to gather context) with Position-wise Feed-Forward Networks (where each token independently processes that context), wrapped inside residual connections and Layer Normalization, the Transformer achieves dramatically faster training times on parallel hardware while capturing long-range dependencies more effectively than previous models. Beyond setting new state-of-the-art records in English-to-German and English-to-French machine translation at a fraction of the training cost, this modular Encoder-Decoder design became the foundational blueprint for almost every modern Large Language Model (LLM) today.
