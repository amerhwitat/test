# Chimera Smart Model — Training Update

Date: 2026-12-15

## Changes
- Added a readable assistant-authored knowledge base covering Python architecture, machine-learning evaluation, cryptography, Bitcoin address encoding, public-chain auditing, secure software engineering, GUI quality and dataset governance.
- Exposed the knowledge base in a new GUI tab and included it in the Smart Model corpus.
- Changed both active GRU components from 10 layers to 2 layers to make local training practical.
- Increased the default run to 10 epochs and 1,024 synthetic samples per class.
- Added precision, recall, F1, balanced accuracy and a confusion matrix to evaluation reporting.
- Added a GitHub Actions workflow to run tests, retrain the model and upload the checkpoint/report as a 30-day artifact.

## Latest completed local training run

| Metric | Result |
|---|---:|
| Accuracy | 88.78% |
| Balanced accuracy | 88.02% |
| Precision | 100.00% |
| Recall | 76.04% |
| F1 | 86.39% |
| True negatives | 218 |
| False positives | 0 |
| False negatives | 46 |
| True positives | 146 |

The earlier report recorded 60.94% accuracy with 2 epochs and 160 synthetic samples per class. The newer result is directionally improved, but it is not a controlled same-architecture benchmark because architecture, training duration and sample count changed.

## Limitations

All detector metrics are from held-out synthetic byte-pattern samples. They do not establish performance on real wallets or arbitrary real-world random-number generators. The model does not recover private keys from public addresses. The language model is a small character-level RNN, not a general-purpose assistant. The checkpoint from GitHub Actions is delivered as a workflow artifact after that workflow completes.
