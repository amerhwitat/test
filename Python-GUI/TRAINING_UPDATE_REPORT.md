# Chimera Smart Model Training History

## Current run: architecture version 4 (six components)

Command: `python train_smart_model.py --epochs 5 --samples-per-class 1024`

- Host: local Windows, Python 3.8.1, PyTorch 2.4.1+cpu, `device=cpu`.
- Corpus: 17,945 sanitized characters, 77-character vocabulary, sequence length 64.
- Checkpoint written to `models/chimera_smart_model.pt`; metrics in `models/chimera_smart_model_report.json`.
- Fused-ensemble smoke test passed: `language_logits` = (2, 64, 77), `risk_probabilities` = (2, 2), both fused probability rows sum to 1.0.
- Curated knowledge base (`knowledge_base/CHIMERA_MODEL_KNOWLEDGE.md`, 12 sections) was appended to the corpus and is reported as `knowledge_base_included: true`.

### Text-model training loss (architecture v4)

| Epoch | GRU | CNN | Transformer |
|---:|---:|---:|---:|
| 1 | 4.2838 | 4.2398 | 4.3412 |
| 2 | 4.0521 | 3.8837 | 3.7381 |
| 3 | 3.5924 | 3.4985 | 3.3366 |
| 4 | 3.2918 | 3.2780 | 3.1402 |
| 5 | 3.2247 | 3.1560 | 3.0272 |

### Held-out synthetic classifier results (architecture v4)

| Metric | GRU | CNN | Hybrid CNN-GRU |
|---|---:|---:|---:|
| Accuracy | 86.10% | 87.56% | 85.12% |
| Balanced accuracy | 85.15% | 86.36% | 83.78% |
| Precision | 93.92% | 100.00% | 98.46% |
| Recall | 74.33% | 72.73% | 68.45% |
| F1 | 82.99% | 84.21% | 80.76% |

**Scope of these numbers.** The classifiers are evaluated on synthetically generated
256-bit byte layouts (random versus deliberately weak patterns) produced by the training
script itself. They measure nothing about real key material, address ownership or wallet
security, and the model performs no key derivation, no candidate generation and no wallet
discovery. Treat the figures as harness sanity checks, not cryptographic results.

**Corpus composition.** `data/training_corpus.txt` contains sanitized public/educational
text only. Secret-bearing archives are excluded by `SKIP` in `smart_model.py`; the
exclusion rationale for `training_predictions.txt` is recorded in
`data/excluded_training_sources.json`. Address-like and key-like hex is redacted by
`sanitize_text` before it can become a training target.

---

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
