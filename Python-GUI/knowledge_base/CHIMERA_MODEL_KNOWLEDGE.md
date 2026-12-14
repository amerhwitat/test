# Chimera Technical Knowledge Base

**Provenance:** Assistant-authored educational reference notes prepared for this application. This is not ChatGPT's proprietary training corpus, hidden model weights, or private training data. These notes are a readable study resource, not a replacement for current standards or security review.

## 1. Cryptography foundations

Cryptographic systems support confidentiality, integrity, authentication, key agreement and authorization. These are distinct goals. Encryption hides information; a message authentication code or digital signature detects unauthorized modification; authentication establishes an identity or key-possession claim; authorization determines permitted actions. A secure protocol also needs correct serialization, state handling, error behavior, key management and replay protection where applicable.

### Entropy and key lifecycle
Secret keys and security tokens require values from a cryptographically secure random-number generator (CSPRNG). Do not substitute timestamps, ordinary pseudorandom generators, repeated patterns, human-selected phrases or model predictions. A nonce may need uniqueness or unpredictability depending on the construction; a salt is normally public and unique. Key lifecycle includes generation, provisioning, storage, access control, rotation, backup, revocation and secure destruction. Never place private keys, WIFs, seed phrases or credentials in logs, source control, screenshots, telemetry or training data.

### Hashes and password storage
A cryptographic hash maps arbitrary-length input to a fixed-size digest. Important properties include preimage resistance, second-preimage resistance and collision resistance. Hashes are not encryption and have no decryption key. SHA-2 and SHA-3 are general-purpose hash families; BLAKE2 and BLAKE3 are other designs. Password storage is different: use a password-hashing/KDF scheme such as Argon2id, scrypt or a policy-compliant PBKDF2 configuration with a unique salt and recorded parameters. A fast general-purpose hash alone is not a password-storage scheme.

### Symmetric encryption
Symmetric algorithms use a shared secret key. AES and ChaCha20 are common primitives. Prefer authenticated-encryption constructions such as AES-GCM or ChaCha20-Poly1305 when their requirements are met. Authentication tags must be verified; reject modified ciphertext. Nonce/IV requirements are construction-specific. Reusing a nonce with a key in GCM or ChaCha20-Poly1305 can be catastrophic. Associated data authenticates metadata without encrypting it.

### Public-key cryptography and signatures
Asymmetric systems use related public and private keys. Key encapsulation or key agreement establishes shared secrets; digital signatures authenticate messages or authorization statements. ECDSA, EdDSA and RSA are distinct signature families with different parameters and encoding rules. The exact bytes being signed matter: serialization, domain separation, canonicalization and protocol-specific hashing must be correct. A public key is designed to be shared; it does not reveal the private key. A blockchain address is not an encrypted private key.

### PKI and TLS
Public Key Infrastructure binds keys to identities through certificates and trust anchors. Validation includes chain signatures, validity periods, name constraints, key usage, extended key usage, revocation policy and identity/hostname matching. TLS provides authenticated key establishment and protected records when correctly configured. Use maintained libraries, modern protocol versions and strict certificate/hostname verification. Do not disable verification to suppress errors.

### Encoding and serialization
Hex, Base64, Base58, Base58Check, Bech32 and Bech32m are encodings, not encryption. Checksums detect some errors but do not prove ownership. Validate character set, length, prefix, checksum variant, version, network and payload length. Avoid permissive fallback parsing and ambiguous encodings.

## 2. Bitcoin and blockchain engineering

Bitcoin uses secp256k1 for common public-key operations. A valid private scalar is selected from the curve's allowed range using secure randomness; scalar multiplication derives a public point. Address creation then follows protocol-specific hashing, versioning, witness and checksum rules. Reversing this process to recover a private scalar from a public key is not a practical recovery method.

Legacy P2PKH/P2SH addresses use Base58Check. SegWit v0 uses Bech32; Taproot witness v1 uses Bech32m. ScriptPubKey derivation depends on decoded address type and network. Validate the human-readable part, checksum variant, witness version and witness-program length; do not infer everything from a prefix.

Transactions spend unspent transaction outputs (UTXOs) and create new outputs. Inputs reference previous outputs; outputs contain value and locking scripts. Fees are generally input value minus output value. Confirmations represent block inclusion; mempool status is provisional. A public address balance is an indexer's view of associated outputs, not necessarily a complete wallet balance across scripts, accounts or chains.

Proof of Work makes block production costly and supports consensus under protocol assumptions. Full nodes validate blocks and transactions independently. Difficulty adjustment, block weight, transaction relay, fee markets and reorganization behavior are separate protocol topics. An explorer API is a data service, not a consensus authority.

Wallets manage key material, derivation paths, scripts, transaction construction, signing and backup. HD wallets derive structured key trees from seed material under standardized schemes. Seed phrases encode entropy and checksum and are highly sensitive secrets. Never request, store, upload or train on a real seed phrase. Bulk public-address queries can reveal relationships and user interests to the explorer provider; explain privacy implications and query only addresses the user is authorized to inspect. Use testnet or regtest for development.

Smart-contract platforms add programmable state transitions, virtual machines, gas/resource metering, account models and token standards. Security review considers reentrancy, access control, arithmetic assumptions, oracle dependencies, front-running, denial of service and upgrade authority. Unit tests are not a security audit.

## 3. CNN — convolutional neural networks

A convolutional neural network applies learned local filters across spatial or temporal dimensions. In images, early filters may respond to edges and textures; deeper layers combine local features. Common blocks include convolution, activation, normalization, pooling/striding, residual paths and a task-specific head.

Kernel size controls local receptive field; stride controls movement; padding controls boundaries; dilation expands receptive field. Channel count controls feature width. Depthwise-separable convolution can reduce compute. A one-dimensional CNN treats time or token position as its spatial axis. For next-token prediction, use causal padding so a position cannot see future tokens. For classification of an already observed sequence, non-causal convolutions can be appropriate.

CNNs are used in image classification, object detection, segmentation, inspection, spectrogram analysis and time-series classification. They can be efficient and parallelizable, but long-range dependencies may require deeper receptive fields, dilation, attention or hybrid architectures.

## 4. RNN, LSTM and GRU

A recurrent neural network processes a sequence while maintaining a hidden state. The state is updated using the current input and prior state. This models order and temporal context, but vanilla RNNs can suffer vanishing or exploding gradients over long sequences.

Long Short-Term Memory (LSTM) networks add input, forget and output gates plus a cell state. Gated Recurrent Units (GRUs) use update and reset gates with a simpler state structure. LSTMs and GRUs often learn longer dependencies more reliably than vanilla RNNs, although recurrent computation is sequential and can limit parallelism.

For character/token language modeling, inputs are shifted to predict the next symbol. Teacher forcing trains on ground-truth previous tokens; generation feeds predictions back into the next step. Vocabularies map symbols to IDs. Padding/masking must prevent padded positions affecting loss. Sequence splits should respect time/source boundaries to prevent leakage.

RNNs are used in time-series forecasting, event streams, speech/sensor processing, sequence classification and compact language models. Hidden-state compression can limit very long context.

## 5. CNN vs RNN and hybrid designs

CNNs emphasize local patterns and process positions in parallel; RNNs propagate a state through sequence order. CNNs can suit short fixed-window pattern detection; recurrent models can suit ordered streams with evolving state. Hybrid models can use convolution for local feature extraction and recurrence for temporal aggregation. Choose based on data shape, latency, interpretability, deployment hardware and controlled benchmarks—not fashion.

## 6. Transformers and attention

Transformers use attention to combine information across positions. Self-attention computes query-key compatibility scores and uses them to weight value vectors. Multi-head attention learns multiple relation subspaces. Positional encodings represent order; feed-forward blocks, residual connections, normalization and masks complete common architectures. Causal masks prevent future-token leakage during autoregressive generation.

Transformers parallelize training across sequence positions more effectively than recurrence, but attention memory/compute can grow quickly with sequence length. Retrieval-augmented generation supplies external documents at inference time; it does not automatically retrain model weights or guarantee that retrieved sources are correct. Inspect and cite evidence.

## 7. Machine-learning workflow and evaluation

Define the task and target before collecting data. Establish a simple baseline. Audit labels, duplicates, leakage, missing values, licensing and class imbalance. Split data before fitting transforms. Fit normalization, tokenization and feature selection only on training data; apply learned transforms to validation/test sets.

Use validation data for model selection and preserve a final test set for one-time evaluation. Leakage can arise from duplicate windows, shared entities across splits, future timestamps, preprocessing on all data or labels encoded in filenames. Overfitting means learning training-specific detail; underfitting means insufficient model capacity or training.

For classification, report accuracy, precision, recall, F1, balanced accuracy, confusion matrix and calibration where relevant. Precision is the fraction of positive predictions that are correct; recall is the fraction of actual positives found. Balanced accuracy averages class recalls. For regression, consider MAE/RMSE and task-specific costs. Compare simple baselines and ablations; repeat across seeds where feasible.

Training loss measures fit to an objective, not factuality or real-world utility. Synthetic validation scores apply only to the tested generator distributions. A model may learn artifacts of a synthetic generator rather than the intended property. Document data provenance, preprocessing, redactions, random seeds, software versions, hyperparameters, model architecture and checkpoint hashes.

## 8. Python and software architecture

Separate presentation, domain logic, persistence, external-service adapters and model code. Use type hints, small functions, explicit exceptions and testable boundaries. Keep training/network tasks off the GUI thread. In Tkinter, schedule UI updates through the main event loop; do not mutate widgets from worker threads.

Treat ZIP/text imports as untrusted. Enforce file-size limits, reject path traversal, validate encoding/schema, avoid executing imported Python scripts and write exports atomically. Use subprocess argument arrays rather than shell interpolation. Keep secrets out of logs/configuration. Pin or constrain dependencies and record build versions. Build executables on native target OS runners; source tests alone do not prove a packaged executable works.

## 9. Operating systems, networking and databases

Operating systems manage processes, threads, memory, filesystems, devices, scheduling, permissions and isolation. Understand user/kernel boundaries, virtual memory, synchronization, deadlocks, IPC and crash recovery. Networking includes IP addressing, routing, TCP reliability, UDP datagrams, DNS, TLS, HTTP semantics, timeouts and congestion. Databases require transactions, isolation, durability, indexes, query planning, backups, migrations and access control.

Network clients need bounded timeouts/retries with backoff, schema/range validation and clear stale/unavailable states. A successful HTTP response does not guarantee a valid or trustworthy payload. Persistent application state should be versioned and recoverable.

## 10. Cybersecurity and secure development

Threat modeling identifies assets, trust boundaries, adversaries and attack surfaces. Apply least privilege, defense in depth, secure defaults, input validation, output encoding, dependency review and incident-response planning. Authentication is not authorization. Encryption does not replace access control. A vulnerability scanner is not a substitute for code review, penetration testing or secure design.

For wallet tools, default to read-only inspection. Keep private-key guessing/recovery, seed discovery, signing, broadcasting and sweeping outside this research application. Do not infer secrets from public addresses or public keys.

## 11. Data engineering, statistics and scientific computing

Pipelines should be deterministic, observable, restartable and auditable. Track source, schema, transformations, row counts, exclusions, redactions and checksums. Distinguish missing from zero; validate units, time zones, encoding and numeric ranges. Scientific computing requires probability, statistical uncertainty, linear algebra, vectorization, floating-point precision and overflow awareness.

## 12. HCI, accessibility and responsible model use

Interfaces need clear hierarchy, labels, keyboard navigation, visible focus, scalable text, sufficient contrast and non-blocking progress. Icons need text labels or accessible names. Avatars are decorative and are not authentication. Provide a neutral default avatar.

The bundled Chimera models are compact educational research models, not general-purpose assistants. The text models learn character-level statistical patterns; CNN/GRU classifiers use controlled synthetic byte patterns. Their metrics do not prove real-world key safety, production entropy quality or detection of arbitrary weak random generators. They cannot recover private keys from addresses. Treat model outputs as research signals requiring independent verification.


## 13. Bitcoin wallet-generation anomaly research (sanitized public metadata)

### Research question and evidence classes
Historical community reports describe possible weak or unsafe wallet-generation practices in which public blockchain identifiers or public text were incorrectly reused as deterministic secret material. The reported source categories include block identifiers, transaction identifiers, Merkle roots, and repeated hashing of human-readable words or public address strings. These are incident hypotheses and reported observations, not proof that a particular wallet provider, exchange, mining pool, or developer was compromised. Preserve source attribution and distinguish reported claims from independently verified chain facts.

Public blockchain identifiers such as block hashes, transaction IDs, and Merkle roots are public metadata. They can be classified by their role and checked against independently operated block explorers or full-node data. A public identifier must never be transformed into a private key, used as a signing secret, or treated as evidence that a wallet was safely generated. Likewise, a SHA-256 digest of a public address is not an acceptable key-generation method: the digest would be predictable to anyone who knows the address and is not a secure random secret.

### Safe detection and defensive analysis tasks
A defensive model may:
- classify a record as a block hash, transaction ID, Merkle root, public address, public-key encoding, or ordinary text using schema and provenance;
- flag code paths that feed public identifiers, user names, timestamps, fixed constants, or unsalted public strings into wallet secret-generation APIs;
- review wallet-generation source code for CSPRNG use, correct entropy handling, key derivation, dependency integrity, and suspicious deterministic fallback paths;
- correlate public transaction timestamps, inputs, outputs, and address reuse to describe possible rapid fund movement without asserting ownership or intent;
- produce provenance-aware incident timelines and distinguish confirmed transaction facts from a report author's interpretation;
- recommend remediation: stop affected wallet generation, preserve forensic logs without secrets, rotate/recreate keys in a trusted wallet where appropriate, move funds only under the legitimate owner's control, review builds and dependencies, and notify affected users through an incident-response process.

### Cryptographic and evidentiary limits
A cryptographic hash is deterministic and public when its input is public. Hashing a public value does not create entropy. A secure wallet must obtain secret key material from a cryptographically secure random-number generator or a standardized, properly implemented secret-seed derivation process. Never use a language model, blockchain data, public keys, public addresses, transaction metadata, or a list of candidate values to generate, predict, rank, recover, test, or access private keys.

Transaction timing and consolidation patterns can support an investigation but do not by themselves establish theft, malware, insider involvement, common ownership, or intent. Address clustering is probabilistic and can be confounded by exchanges, custodians, CoinJoin, shared wallets, batching, and service architecture. Label conclusions as hypotheses unless supported by independent forensic evidence.

### Training boundary and limitations
This section is intentionally curated prose, not a dataset of raw address/digest pairs. Public addresses and public identifiers from the supplied OCR were not copied into model targets. WIF strings, raw private-key scalars, SHA-256 outputs explicitly described as private keys, secret candidates, and key-prediction records are excluded. The model may learn terminology and defensive review concepts from this section; it is not trained to derive private keys, match public identifiers to secret scalars, or identify spendable wallets.

The current sequence-risk classifier is trained on controlled synthetic random-versus-patterned byte sequences. Its metrics do not measure detection of real compromised wallets, malicious wallet software, weak entropy in production, or suspicious blockchain fund flows. Any production detector needs a separately curated, independently labeled, non-secret public-metadata dataset and a leakage-resistant evaluation.
