# Chimera Python-GUI — Unified Crypto & CNN/GRU Research Studio

A Tkinter desktop application for cryptographic learning, Bitcoin public-data utilities, Python source inspection, and compact neural-model experiments.

## Curriculum and knowledge base

The Knowledge Base tab and `knowledge_base/CHIMERA_MODEL_KNOWLEDGE.md` cover:
- Cryptography: entropy, key lifecycle, hashing, password KDFs, symmetric/AEAD encryption, public-key cryptography, signatures, PKI, TLS, encoding and serialization.
- Bitcoin/blockchain: secp256k1 concepts, Base58Check, Bech32/Bech32m, ScriptPubKey, UTXOs, transactions, consensus, wallets, smart-contract security and privacy.
- Neural networks: CNNs, causal 1D convolutions, RNNs, LSTM, GRU, attention and Transformers.
- ML practice: data provenance, leakage, splits, optimization, regularization, classification metrics, reproducibility and deployment.
- Core engineering: Python, operating systems, networking, databases, cybersecurity, data engineering, statistics, HCI and accessibility.

These are assistant-authored educational notes, not ChatGPT proprietary training data or model weights.

## Four trained model components

1. Character-level GRU text model: next-character prediction over sanitized technical notes.
2. Causal 1D CNN text model: next-character prediction with left-only padding.
3. Two-layer GRU sequence classifier: controlled synthetic secure-random vs deliberately weak byte-pattern examples.
4. 1D CNN sequence classifier: same synthetic sequence task.

The classifier metrics are synthetic-only; they do not establish real-world wallet security or production entropy quality. These compact models are educational, not general-purpose chat assistants, and cannot recover private keys from public addresses.

## Run and build

```bash
python -m pip install -r requirements.txt
python main.py
python build_all.py --train --epochs 5 --samples-per-class 1024
```

Run builds on the target operating system. Windows: `build_windows.bat`; Linux: `build_linux.sh`; macOS: `build_macos.sh`. The unified build script generates the Chimera icon and four generic avatars, compiles active modules, runs tests, optionally trains the models, creates a one-file PyInstaller executable, and assembles a release ZIP with the model report, knowledge base and available sanitized source/text archive.

Windows output: `dist/ChimeraPythonGUI.exe` and `dist/ChimeraPythonGUI-Windows-Release.zip`.

## Imported sources and security

The complete integrated distributable preserves 38 legacy Python scripts and 12 legacy TXT resources, including 22 Python and 9 TXT files from the latest `python-btc.zip`. Legacy scripts are view/export-only; they are not executed by the active GUI. Address/key/prediction TXT datasets are represented by sanitized summaries and excluded from generative training.

Active tools focus on deterministic test-vector verification and read-only public address inspection. The app does not implement unknown-key guessing, private-key recovery, seed discovery, signing, transaction broadcasting or fund sweeping. Public explorer lookups can disclose queried addresses to third parties; use only addresses you are authorized to inspect.

See `TRAINING_UPDATE_REPORT.md` for the most recent local model results and `BUILD_STATUS.txt` for artifact status.
