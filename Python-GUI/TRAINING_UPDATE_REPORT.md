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


## Architecture version 4 update — training pending

The current source adds a causal Transformer language model and a hybrid CNN-GRU sequence classifier. The integrated model now contains six trainable components: GRU/CNN/Transformer language heads and GRU/CNN/CNN-GRU sequence heads. The three language heads are fused by mean logits; the three classifier heads are fused by mean class probabilities. The training script now smoke-tests all fused outputs and probability normalization.

**Important:** this source update does not itself create new trained weights. The version 4 checkpoint and metrics must be produced by a successful run of `python build_all.py --train` or the GitHub Actions training job. Until that run completes, the metrics above remain historical and must not be presented as version 4 results.
