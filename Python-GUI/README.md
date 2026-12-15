# Chimera Python-GUI — Unified Crypto & CNN/GRU/Transformer Research Studio

A Tkinter desktop application for cryptographic learning, multi-chain public wallet research, Python source inspection, and compact CNN/GRU neural-model experiments.

## Curriculum and knowledge base

The Knowledge Base tab and `knowledge_base/CHIMERA_MODEL_KNOWLEDGE.md` cover:
- Cryptography: entropy, key lifecycle, hashing, password KDFs, symmetric/AEAD encryption, public-key cryptography, signatures, PKI, TLS, encoding and serialization.
- Bitcoin/blockchain: secp256k1 concepts, Base58Check, Bech32/Bech32m, ScriptPubKey, UTXOs, transactions, consensus, wallets, smart-contract security and privacy.
- Neural networks: CNNs, causal 1D convolutions, RNNs, LSTM, GRU, attention and Transformers.
- ML practice: data provenance, leakage, splits, optimization, regularization, classification metrics, reproducibility and deployment.
- Core engineering: Python, operating systems, networking, databases, cybersecurity, data engineering, statistics, HCI and accessibility.

These are assistant-authored educational notes, not ChatGPT proprietary training data or model weights.

## Six trained model components

1. Character-level GRU language model: next-character prediction over sanitized technical notes.
2. Causal 1D CNN language model: next-character prediction with left-only padding.
3. Two-layer causal Transformer language model: masked self-attention for next-character prediction.
4. Two-layer GRU sequence classifier: controlled synthetic random-vs-patterned byte examples.
5. 1D CNN sequence classifier: the same synthetic sequence task.
6. Hybrid CNN-GRU sequence classifier: parallel convolutional and recurrent feature extraction.
The three language heads are fused by averaging logits; the three sequence classifiers are fused by averaging class probabilities. All six components are trained into one checkpoint and validated with a forward-pass smoke test. The expanded curriculum run (2026-12-15) trained on 28,820 characters; see TRAINING_UPDATE_REPORT.md for exact run provenance, checkpoint hash and synthetic-only metrics.

The classifier metrics are synthetic-only; they do not establish real-world wallet security or production entropy quality. These compact models are educational, not general-purpose chat assistants, and cannot recover private keys from public addresses.

## Run and build

```bash
python -m pip install -r requirements.txt
python main.py
python build_all.py --train --epochs 5 --samples-per-class 1024
```

Run builds on the target operating system. Windows: `build_windows.bat`; Linux: `build_linux.sh`; macOS: `build_macos.sh`. The unified build script generates the Chimera icon and four generic avatars, compiles active modules, runs tests, optionally trains the models, creates a one-file PyInstaller executable, and assembles a release ZIP with the model report, knowledge base and available sanitized source/text archive.

Windows output: `dist/ChimeraPythonGUI.exe` and `dist/ChimeraPythonGUI-Windows-Release.zip`. The GitHub Actions workflow `.github/workflows/build-python-gui.yml` builds the native Windows executable on `windows-latest` (alongside Linux and macOS builds) and uploads platform-specific artifacts. The Windows executable uses the stored `assets/icons/app.png` artwork converted to multi-resolution `chimera.ico`; the existing `terminal.png`, `security.png`, `code.png`, and `science.png` assets are used for GUI toolbar buttons. The workflow is triggered by changes under `Python-GUI/`.

## Repository-wide Python inventory

The `data/repository_python_inventory.json` snapshot records 1,353 tracked Python files and 81 path-based entrypoint candidates across 17 repositories as of 2026-12-15. It includes blob IDs for duplicate detection. Use the Repo Python Catalog tab to browse candidates and open their upstream source. The Refresh action scans repositories visible to the public GitHub API; private repositories require a local `GITHUB_TOKEN`. The Collect Sources tab can clone and collect Python/dependency files, subject to repository access. No source is executed automatically. Full integration requires per-program license, dependency, security and compatibility review.

## Imported sources and security

A historical import manifest records 22 Python filenames and 9 TXT filenames from `python-btc.zip`. The original ZIP payload is not present in this source checkout, so those 31 files are not bundled here yet. Use Python Sources → Import ZIP to load the original archive locally. Imported Python files are view/export-only and never executed by the active GUI. Imported TXT data is sanitized before local storage; secret-like values and wallet prediction records are excluded from training and release packages. The repository-wide catalog separately indexes tracked Python paths across 17 repositories; candidate flags are heuristic and do not mean the programs have been integrated.

Active tools focus on deterministic test-vector verification and read-only public address inspection. The app does not implement unknown-key guessing, private-key recovery, seed discovery, signing, transaction broadcasting or fund sweeping. Public explorer lookups can disclose queried addresses to third parties; use only addresses you are authorized to inspect.

See `TRAINING_UPDATE_REPORT.md` for the most recent local model results and `BUILD_STATUS.txt` for artifact status.


## Safe I/O reverse-engineering workbench

The **I/O Reverse Engineering** tab fits an interpretable decision-tree surrogate to observed input/output examples in a local CSV/TSV file. Select the output column, train, then provide a JSON object containing the input column names to estimate an output. It reports held-out accuracy for classification or MAE/R² for numeric regression. This is behavioral approximation from examples, not source-code decompilation and not a guarantee that the original system has been recovered.

### Dataset safety boundary

The attached `python-btc.zip` contains `training_predictions.txt` records in the form `target_hex ; input_hex ; predicted_target_hex ; status`. Inspection shows that the first field contains private-key-like scalars and the second contains elliptic-curve public keys. That dataset is explicitly excluded from training and prediction. The workbench rejects that filename, sensitive key/public-key/target headers, public-key encodings and 256-bit hex values. It also rejects common wallet/key dataset names. Do not rename sensitive data to bypass these safeguards.

Use non-secret examples such as sensor input → device state, formula input → expected numeric result, benign API request fields → response category, or software configuration → expected status. The workbench does not recover source code, cryptographic secrets, credentials or wallet access.


## Persistent learning and public lookup

The **Learning Hub** adds an opt-in local JSON knowledge store at
`knowledge/learning_database.json` (under the user's application data directory
for packaged builds). It records explicit user corrections, source-attributed
Wikipedia summaries, verified input/output prediction outcomes, and address
lookup results. The UI exposes the database counts and provenance.

- User corrections are stored as feedback examples, not silently treated as verified facts.
- Public research is fetched from Wikipedia's public API and stored with source URLs and retrieval timestamps; entries remain marked `unreviewed`.
- Address/place lookup uses OpenStreetMap Nominatim. Each explicit lookup is recorded locally; queried locations may be sensitive.
- Prediction self-review compares a prediction with an actual output supplied by the user and reports aggregate accuracy. The user can prepare a new CNN/GRU corpus from curated notes, explicit corrections, verified outcomes, and web entries individually approved for training; the model checkpoint changes only after a separate training run.
- Text resembling passwords, API tokens, private keys, wallet addresses, public-key dumps, or 256-bit hex material is rejected from the learning store.
- Internet responses are bounded, source-attributed reference data. Local search retrieves curated notes, user corrections, and collected summaries. The application does not execute downloaded content or self-modify its code.

The bundled `training_predictions.txt` remains excluded: its documented target/input format contains private-key-like targets and elliptic-curve public keys. It must not be used to train a key-prediction system.


## Multi-chain wallet explorer

The **Wallet Explorer** tab supports read-only public address inspection for Bitcoin mainnet and the Ethereum, Optimism, BNB Smart Chain, Polygon, Arbitrum One, Base and Gnosis EVM networks. It displays native-coin balances, recent transactions, and (where the selected explorer exposes the endpoint) ERC-20 token balances and token-transfer history. BNB Smart Chain currently uses the official public RPC for native BNB balance only; indexed transaction/token history is not claimed for that network. Bitcoin lookups use mempool.space; EVM lookups use public Blockscout-compatible APIs. Providers can rate-limit requests, change endpoints, or return incomplete token metadata; results are not a substitute for an independently verified wallet balance.

The payment composer creates a Bitcoin BIP-21 or EVM EIP-681 wallet handoff URI for native-coin transfers. It does **not** import seed phrases, hold keys, sign transactions, estimate/guarantee fees, or broadcast transactions. The user must open the request in a trusted wallet/hardware wallet, verify the chain, recipient, amount and fee, and approve/sign there. No transaction is sent by this application. Token transfers are not enabled in the composer. Never paste seed phrases or private keys into this application.

### Model scope and honest capability statement

The included CNN/GRU system is a locally trainable educational research model (character-level text prediction plus synthetic byte-pattern classification), not a general-purpose superintelligence or a production-grade autonomous agent. It can learn patterns from approved, sanitized technical corpora and report training metrics; it cannot reliably answer arbitrary questions, infer wallet secrets, recover private keys, or establish cryptographic security. The Learning Hub provides source-attributed retrieval and feedback storage, with human review before examples are admitted to training.

## Integrated Smart Model and icon set

The Smart Model jointly trains a character GRU, causal character CNN, causal Transformer language model, GRU sequence classifier, CNN sequence classifier, and hybrid CNN-GRU classifier. The integrated model fuses three language-model logits and averages three classifier probability distributions; the training script runs a six-component forward-pass and probability-normalization smoke test before writing the checkpoint. Synthetic sequence validation is a controlled research exercise, not a cryptographic-security test or a general-purpose intelligence benchmark.

The desktop uses the stored `assets/icons/app.png` artwork for its Chimera application icon and generates matching ICO/ICNS/PNG formats at startup/build time. Contextual toolbar and action icons are generated under `assets/icons/` (brain, wallet, database, search, save, send, folder, network, chart, refresh, address, settings); existing code, science, security, and terminal icons remain in use. See `assets/icons/ICON_MAP.md`.


## Appearance themes and smart wallet-file import

The GUI now includes a persistent appearance selector with Dark, Light, Midnight,
Emerald, Rose, Solarized, Ocean, Graphite, Lavender, and High Contrast palettes.
The selected palette is saved locally in `settings.json`; it styles the ttk
workspace, tables, inputs, and text areas.

The **Bulk Address Audit** importer reads CSV and TXT files, detects common
header aliases for public addresses, public keys, transaction IDs, and private-key
columns, and presents separate public-address, public-key, and transaction lists.
Bitcoin mainnet address checks include Base58Check P2PKH/P2SH and Bech32/Bech32m
native SegWit, P2WSH, and Taproot forms. Supplied secp256k1 public keys are
classified as compressed or uncompressed and used to derive the corresponding
public address encodings: compressed/uncompressed P2PKH, nested SegWit
P2SH-P2WPKH, and native SegWit P2WPKH. A supplied address can be matched against
those public-key-derived forms.

Address-only balance lookups remain read-only and use the public mempool.space
API. A public address alone cannot reveal whether a legacy P2PKH address was
created from a compressed or uncompressed public key; likewise, a P2SH address
does not reveal its redeem script. Those cases are labelled as ambiguous rather
than guessed. The app does not derive addresses from private keys, inspect
private-key cell contents, sign transactions, or broadcast payments. A detected
private-key column is reported only as present; its values are not loaded into
the UI, logs, model corpus, reports, or network lookups. Unlabelled 64-character
hex strings in TXT files are not presumed to be transaction IDs.


## Desktop appearance and wallet dataset import

The desktop appearance selector offers Dark, Light, Midnight, Emerald, Rose, Solarized, Ocean, Graphite, Lavender and High Contrast palettes. The selection is saved locally in `settings.json` and restored on the next launch.

The **Bulk Address Audit** tab imports header-aware CSV and TXT datasets. It recognizes public address, public key, transaction ID and private-key column headers (including common aliases), then separates validated public addresses, curve-validated compressed/uncompressed secp256k1 public keys and transaction IDs into distinct lists. Public keys can be mapped locally to compressed P2PKH, uncompressed P2PKH, nested SegWit P2SH-P2WPKH and native SegWit P2WPKH address forms. Address-only classification also recognizes legacy P2PKH/P2SH, native P2WPKH/P2WSH and Taproot P2TR.

Private-key column names are detected for awareness, but secret cells are discarded after file parsing. They are not displayed, exported, passed to derivation, used for model training, or sent to public explorers. Unheaded 64-character hexadecimal TXT lines are treated as ambiguous rather than assumed to be transaction IDs. Public address lookups are optional and read-only; they can expose queried public addresses to the selected third-party explorer. Results include confirmed and pending BTC balance, funded/spent satoshis, transaction counts, address type and provider metadata. A public address balance is a point-in-time explorer result, not proof of ownership or a guarantee of spendable funds.


## Wallet recovery and spendability diagnostics

The **Recovery & Spendability** workspace provides two offline audits for wallets and signature records you are authorized to examine:

- UTXO JSON analysis distinguishes wallet-reported spendable/locked/unsolvable outputs, immature coinbase outputs, unconfirmed outputs, dust, and fee-uneconomical outputs. It estimates fee/net value from supplied vbytes and fee-rate inputs. This is diagnostic only; it cannot override Bitcoin consensus locks, wallet script conditions, mempool policy, or make genuinely unspendable outputs spendable.
- ECDSA signature CSV audit detects repeated `r` values, a warning sign for nonce reuse or signature-domain mistakes. It reports occurrences and source rows only; it does not recover or reveal private keys.

For a lost physical wallet, use the original wallet provider's documented recovery process with your own verified seed backup, recovery file, or hardware-wallet backup. Never paste seed phrases, WIF keys, passwords or raw wallet files into this application. The tool does not crack arbitrary addresses, search keyspaces, hide activity from trackers, sign transactions or broadcast/sweep funds. Both diagnostics run locally and do not contact blockchain services.
