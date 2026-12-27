# Attention Is All You Need

- **Authors / year:** Google
- **Link:** https://arxiv.org/pdf/1706.03762
- **Date read:** 27/12/2026

## Problem it solves
- **The old problem:** Recurrent models (like LSTMs and GRUs) had to read a sentence word by word from left to right. You could not compute step 10 until step 9 finished, which wasted modern GPU speed.
- **The Transformer fix:** Self-attention processes all words in a sentence at the exact same time, cutting training time dramatically.
- **The old problem:** In long paragraphs, information from the beginning had to pass through dozens of sequential steps to reach the end, causing early context to fade or distort.
- **The Transformer fix:** Any two words have a direct attention connection in a single step, regardless of how far apart they sit in the text.
- **The old problem:** Earlier sequence models compressed context into narrow hidden states or fixed local windows (in CNNs), making it hard to track multiple relationships at once.
- **The Transformer fix:** Multi-head attention lets the model simultaneously track grammar, word meaning, and pronoun references in parallel.
## Main idea (in my own words)
- **Look at everything at once (Self-Attention):** Instead of reading a sentence word-by-word, every word directly checks how relevant every other word is to its meaning.
- **Track multiple clues simultaneously (Multi-Head Attention):** The network runs several parallel "spotlights" at once—one might focus on grammar, another on who did what to whom, and another on word meaning.
- **Keep track of word order (Positional Encoding):** Because processing everything at once loses word order, the model stamps a position tag onto each word before reading it.

## How they tested it
The authors tested their model mainy having it translate millions of English sentences into German and French, comparing its translations against human ones to grade accuracy. It beat every existing state-of-the-art model while training in just a few days—a fraction of the time and computing power older systems needed. To prove it wasn't just good at translation, they also tested it on mapping out English sentence grammar, where it again matched or outperformed specialized models, and ran smaller tests tweaking individual settings to see which parts of their design mattered most.

## What I'd try next / how it connects to my work

