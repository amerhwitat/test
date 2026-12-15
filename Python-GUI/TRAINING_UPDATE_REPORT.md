# Chimera Smart Model Training History

## Architecture version 4 — expanded curriculum training verified

**Training run:** [GitHub Actions run 49486766939](https://github.com/amerhwitat/test/actions/runs/49486766939), training job completed successfully on the Python-GUI repository branch. The artifact contains the trained joint checkpoint, report, sanitized corpus and corpus manifest.

- Six trainable components: character-level GRU, causal 1D CNN and causal Transformer language models; GRU, CNN and hybrid CNN-GRU synthetic sequence classifiers.
- Five epochs; 28,820 training characters; vocabulary size 78; sequence length 64.
- 1,024 synthetic samples per class for the sequence-classification task.
- Ensemble forward-pass and probability-normalization smoke test passed.
- Knowledge-base sources include CHIMERA_MODEL_KNOWLEDGE.md and EXPANDED_CRYPTO_ML_CURRICULUM.md.

### Held-out synthetic sequence metrics

| Model head | Accuracy | Balanced accuracy |
|---|---:|---:|
| GRU | 81.71% | 79.95% |
| CNN | 86.34% | 85.03% |
| Hybrid CNN-GRU | 88.29% | 87.21% |

These are metrics on controlled synthetic sequence families only. They are not measures of production entropy quality, cryptographic security, or wallet safety. The language heads are compact character-level predictors, not general-purpose LLM assistants.

### Artifact provenance

- Checkpoint SHA-256: `c96e0b35179964012fc257d5a0011d38d8465f8d093487e1152220edcdfe9239`
- Training corpus SHA-256: `ca6bb6c17771b662c3e42334a8739a05a05206608be2296ceee298bcf427a157`
- Report SHA-256: `5d44f5aa13926c883fc80a9e0989094c621d57e5150b1cb9bec54213a92b2c3a`
- Model artifact ZIP SHA-256: `b65400791d3912d056495a87f1ed1f4305467a4cc5e079e5500b6d04417a6a63`
- Artifact: `Chimera-CNN-GRU-trained-model`, workflow run `49486766939`.

The checkpoint is distributed as a build artifact; the model registry stores hashes and training metadata only. It does not store weights in the peer-mesh JSON database.

## Safety and scope

Training uses sanitized educational technical notes. Address lists, private-key-like values, WIFs, mnemonics, candidate-key predictions and wallet discovery data are excluded. No private-key recovery, key guessing, signing, transaction broadcasting or fund sweeping is implemented.
