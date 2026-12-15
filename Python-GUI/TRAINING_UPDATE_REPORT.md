# Chimera Smart Model Training History

Historical run: architecture version 2. Local CPU run: PyTorch 2.10.0, five epochs, 1,024 synthetic samples per class. The metrics below belong only to that earlier four-component run.

## Components
- Two-layer character-level GRU language model, trained for next-character prediction on sanitized technical notes.
- Causal 1D CNN character-level language model, trained on the same corpus with left-only padding to prevent future-character leakage.
- Two-layer GRU synthetic sequence classifier.
- 1D CNN synthetic sequence classifier.

## Text-model training loss

| Epoch | GRU | CNN |
|---:|---:|---:|
| 1 | 4.5861 | 4.4948 |
| 2 | 3.8332 | 3.6980 |
| 3 | 3.6685 | 3.4280 |
| 4 | 3.4965 | 3.1777 |
| 5 | 3.3593 | 2.9944 |

## Held-out synthetic classifier results

| Metric | GRU | CNN |
|---|---:|---:|
| Accuracy | 81.95% | 83.66% |
| Balanced accuracy | 80.65% | 82.09% |
| Precision | 92.48% | 100.00% |
| Recall | 65.78% | 64.17% |
| F1 | 76.88% | 78.18% |

GRU confusion matrix: TN 213, FP 10, FN 64, TP 123. CNN: TN 223, FP 0, FN 67, TP 120.

## Limitations

Classifier metrics come only from held-out samples of the controlled synthetic generator families. They do not demonstrate production entropy quality, wallet safety, or detection of arbitrary real-world weak random generators. The text models are compact character-level predictors, not general-purpose assistants. No private-key recovery, candidate generation, wallet discovery, signing or transfer is implemented.


## Architecture version 4 — verified baseline training

The integrated model contains six trainable components: GRU/CNN/Transformer language heads and GRU/CNN/CNN-GRU sequence heads. The language heads are fused by mean logits; the classifiers are fused by mean class probabilities.

**Verified baseline run:** GitHub Actions run [49429103373](https://github.com/amerhwitat/test/actions/runs/49429103373) completed successfully on commit `723cac98d035129691720097461797801348cdd3`. It trained for five epochs with 1,024 synthetic samples per class, processed 17,945 language-model characters, and produced a checkpoint plus a passing ensemble forward-pass/normalization smoke test. The model included GRU, causal CNN and causal Transformer language heads, and GRU, CNN and hybrid CNN-GRU synthetic classifiers. This baseline run predates the expanded curriculum file added in the next revision.

Baseline held-out synthetic metrics: GRU accuracy 73.66%, balanced accuracy 73.45%; CNN accuracy 89.51%, balanced accuracy 88.55%; hybrid CNN-GRU accuracy 85.85%, balanced accuracy 84.49%. These are synthetic-only task metrics and do not measure cryptographic strength or wallet-security performance.

## Expanded curriculum retraining — queued for the next CI revision

A new assistant-authored curriculum now covers entropy and CSPRNGs, hashes/MACs/KDFs, AEAD, elliptic-curve signatures, BIP32/BIP39/BIP44, Bitcoin address encodings, UTXOs, Script, multisignature, PSBT, CNN design, RNN/LSTM/GRU, causal Transformers, reinforcement-learning fundamentals, evaluation methodology, Python integration, and defensive wallet-data handling. `smart_model.py` now includes every Markdown knowledge-base file in training and records the corpus SHA-256. The updated checkpoint and metrics must be verified by the next successful CI training run; baseline metrics above are not claimed for the expanded corpus.
