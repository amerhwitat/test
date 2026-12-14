# Python-GUI — Chimera Smart Research Studio

Unified Tkinter desktop application combining repository/source browsing, source collection, Bitcoin test-vector verification, address derivation and neural research.

## Smart Model
- 2-layer character-level GRU language model trained on sanitized research text.
- 2-layer GRU weak-generator classifier trained only on synthetic secure-random and deliberately weak controls.
- REINFORCE policy-gradient reward head with positive reward for correct synthetic classification and negative reward for incorrect actions.
- ZIP corpus importer, redaction/exclusion manifest, progress display, PyTorch checkpoint and JSON report.

This is a compact local RNN language model, not a frontier-scale LLM. It does not learn an inverse cryptographic function or recover private keys.

## Supplied training material
The bundled sanitized corpus is based on Generated.txt from the supplied ZIP and the research-notes attachment. Key-like hex values and Bitcoin addresses are redacted. Address lists and candidate/prediction files (btc.txt, trained.txt, training_predictions.txt, btc-mini.txt, BTC-address-recieve.txt, burn-addresses-btc.txt, burn-hex.txt, burn-hex-alone.txt) are excluded from generative training. See data/training_corpus_manifest.json.

Use the Import ZIP corpus button in the Smart Model tab to build a fresh sanitized corpus. The importer redacts private-key-like hex, public-key hex, WIF-like strings and Bitcoin addresses.

## Run and train
    python -m pip install -r requirements.txt
    python main.py
    python train_smart_model.py --epochs 10 --samples-per-class 1024 --samples-per-class 160

The checkpoint and report are written to models/. Tkinter is required. Other tabs retain repository browsing, source collection, CSV verification and deterministic address derivation.

## PyInstaller builds
Run on the target OS (PyInstaller does not cross-compile): bash build_linux.sh, build_windows.bat, or bash build_macos.sh. GitHub Actions builds Linux, Windows and macOS executables and separately trains/uploads a Smart Model checkpoint artifact.

## Security and scientific limits
Never enter wallet seeds or keys controlling funds. No real wallet secrets are used for model training. Synthetic validation accuracy measures only the synthetic weak-generator experiment, not wallet-key recovery. Exact address derivation and verification remain deterministic cryptographic operations.


## Bulk Address Audit (safe, read-only)
Import CSV files with `address`/`public_address`, optional `public_key`/`public_key_hex`, and optional `private_key`/`private_key_hex`; or TXT files with one public address per line. Supplied keys are checked by exact forward derivation, and supplied public keys are checked against addresses and private keys where available. Reports never include private-key values.

The balance monitor queries the public read-only mempool.space address API and reports confirmed plus mempool net balance. It has no wallet signing, private-key guessing, transaction creation, or transfer functionality. Use it only for addresses you are authorized to monitor. Public explorer availability and rate limits apply.


## Imported ZIP utilities and assets

The Imported Utilities tab consolidates address-to-scriptPubKey conversion (Base58Check, Bech32 and Bech32m), decoded-transaction public-key extraction, and the historical-period taxonomy from the supplied ZIP. The main-window app icon is sourced from the user's ChimeraIIOS repository under GPL-3.0-or-later.

Source inventory: hex-segwit-converter.py and gen-hex.py contribute address conversion; copilot_gui_3.py / copilot_gui_2.py contribute public transaction-key extraction; historical_periods.py contributes the chronology catalog. The overlapping c001-c007 and other neural experiments are represented by the existing sanitized GRU research tab.

Private-key generation/search, candidate-key prediction, local WIF/key matching, signing and transfer paths are intentionally not exposed. Key-like/address/prediction datasets are not model training targets. The app does not guess or recover unknown private keys, create/sign transactions, or transfer/sweep funds.


## Curated model knowledge and latest training

The `knowledge_base/CHIMERA_MODEL_KNOWLEDGE.md` file contains assistant-authored reference notes on Python architecture, machine-learning evaluation, cryptography fundamentals, Bitcoin address encoding, public-chain auditing, secure software engineering, GUI quality and dataset governance. These are readable notes prepared for this application—not ChatGPT's proprietary training data or underlying model weights. The training code automatically appends these notes when the supplied corpus does not already contain them. The GUI includes a Knowledge Base tab.

The 2026-12-15 local training run used 10 epochs and 1,024 synthetic samples per class. Held-out synthetic validation: 88.78% accuracy, 88.02% balanced accuracy, 100% precision, 76.04% recall and 86.39% F1. These scores apply only to the synthetic byte-pattern generators used in this experiment; they do not establish real-world wallet security or general weak-RNG detection capability.

The GitHub Actions model workflow retrains and uploads the checkpoint/report as an Actions artifact. The application is a compact character-level RNN, not a general-purpose LLM, and does not recover private keys.
