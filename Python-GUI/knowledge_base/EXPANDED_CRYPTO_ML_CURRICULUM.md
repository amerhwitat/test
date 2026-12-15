# Expanded Cryptography, Blockchain, CNN/RNN and Machine-Learning Curriculum

These assistant-authored notes are educational reference material for the local research application. They are not proprietary model weights, financial advice, or a general-purpose LLM. Training targets are technical language modeling and controlled synthetic classification only. Private-key guessing, address reversal, wallet discovery, and fund movement are not learning objectives.

## Cryptographic foundations

Cryptographic security depends on unpredictable entropy from an operating-system cryptographic random-number generator. A deterministic pseudorandom generator expands a secret seed; it does not create entropy from public data. A secure design separates entropy collection, seed handling, derivation, key storage, rotation, backup, and destruction. Timestamps, transaction identifiers, block hashes, public addresses, and user names are not secret entropy.

A cryptographic hash maps arbitrary input to a fixed-size digest and should resist preimage, second-preimage, and collision attacks. SHA-256 and SHA-3 are general-purpose hash families. HMAC combines a hash with a secret key for message authentication. Password storage requires a deliberately expensive password KDF such as Argon2id, scrypt, or appropriately configured PBKDF2; a fast hash alone is not a password-storage scheme. HKDF derives purpose-separated keys from input key material and context labels.

AES-GCM and ChaCha20-Poly1305 provide authenticated encryption with associated data. Nonce uniqueness is essential: nonce reuse under one key can destroy confidentiality and authenticity. Decryption must verify the authentication tag before exposing plaintext to parsers. Key rotation, versioned ciphertext formats, authenticated metadata, and failure-safe handling are part of the protocol.

Elliptic-curve systems use private scalars and corresponding public points. ECDSA and Schnorr signatures prove authorization over a message without revealing the private scalar. A public key or address is not a reversible encoding of its private key. Discrete-log assumptions and large key spaces make correctly generated private keys computationally infeasible to recover from public identifiers. Compressed or uncompressed public-key serialization is a property of point encoding; an address alone does not always preserve enough information to infer the original serialization.

HD wallet standards such as BIP32 define hierarchical deterministic derivation from a seed; BIP39 defines mnemonic encoding; BIP44 describes a common multi-account path convention. These standards explain how an owner derives keys from a secret seed, not how an observer can derive the seed from addresses. Keep seed phrases and private keys offline, minimize their lifetime in memory, avoid logs and telemetry, use hardware-backed signing where possible, and verify backups through controlled recovery. Never upload secrets to model-training datasets.

## Bitcoin and blockchain data

Legacy P2PKH and P2SH addresses use Base58Check. SegWit v0 addresses use Bech32; Taproot v1 addresses use Bech32m. An address encodes a script commitment or witness program, not a private key. Network prefixes and checksums detect formatting mistakes but do not authenticate ownership. Address parsing should validate alphabet, checksum, witness version, program length, and network.

Bitcoin transactions consume unspent transaction outputs (UTXOs) and create new outputs. Inputs reference previous transaction outputs; scripts and witness data provide authorization. A transaction identifier is a public identifier derived from transaction serialization. A Merkle root commits to a block's transaction identifiers. These public values are not key material and must never be repurposed as private-key seeds.

Bitcoin Script is a constrained validation language. Multisignature policies require multiple independent signatures or keys according to a spending policy. Partially Signed Bitcoin Transactions (PSBT) let participants exchange structured signing data while keeping private keys with their owners. A wallet application should display transaction intent, network, fee, destinations, and change before a trusted signer approves it. This research application is read-only and does not sign or broadcast transactions.

Public explorers can report address balances, transaction history, and UTXO summaries. These observations can be stale, rate-limited, or privacy-sensitive when correlated. Use read-only requests, identify the chain/network, cache responsibly, and distinguish zero balance from API failure. A nonzero public balance is not evidence that the viewer owns the funds.

## Convolutional neural networks

A one-dimensional convolution applies a learned filter over local sequence windows. Kernel width, stride, dilation, and padding determine the receptive field. Stacked convolutions capture progressively longer patterns. Pooling or adaptive pooling can reduce sequence length, while residual connections help train deeper models. For next-token prediction, causal padding must prevent the filter from seeing future characters. Symmetric convolution without a causal mask leaks target information.

A CNN classifier typically maps input features through convolution, nonlinearity, pooling, and a dense output layer. Cross-entropy is common for classification; regression uses losses appropriate to the target scale. Accuracy alone is insufficient: inspect precision, recall, F1, balanced accuracy, confusion matrices, calibration, and per-class performance. Synthetic sequence classification validates code paths, not production security.

## Recurrent neural networks

An RNN updates a hidden state from the current input and previous hidden state. Backpropagation through time computes gradients across sequence steps. Long sequences can cause vanishing or exploding gradients; gradient clipping, careful initialization, normalization, and gated cells can help.

An LSTM uses input, forget, and output gates plus a cell state to preserve information over longer spans. A GRU uses update and reset gates with a simpler state update. GRUs often use fewer parameters; LSTMs provide a distinct memory pathway. Neither architecture guarantees long-range reasoning or reliable factual knowledge. Sequence length, hidden size, batch size, dropout, and learning rate should be tuned using held-out validation data.

Teacher forcing feeds the true previous token during training; inference feeds the model's own previous prediction. This mismatch can cause exposure bias. Sampling temperature, top-k, and nucleus sampling affect generation diversity but do not add factual grounding. A language model predicts token distributions from training data; it does not verify truth.

## Attention and Transformers

Self-attention forms queries, keys, and values. Scaled dot-product attention weights value vectors according to query-key similarity. Multi-head attention learns multiple representation subspaces. Positional information represents token order. A causal attention mask prevents a language model from attending to future tokens. Transformer encoders, decoders, and encoder-decoder models serve different tasks. Context windows and memory limits constrain compact models at inference time.

## Reinforcement learning

A reinforcement-learning problem defines an environment, state, action, transition, reward, and policy. The agent seeks to maximize expected cumulative reward. Value-based methods estimate state or action values; policy-gradient methods optimize a parameterized policy. Exploration must be bounded and safe. Offline reinforcement learning learns from a fixed dataset and is vulnerable to distribution shift and unsupported actions. Reward design can create unintended behavior. This application uses no RL agent to search for secrets, control wallets, or transfer assets.

## Training methodology and evaluation

Split data by source or time when near-duplicates could leak across training and validation. Fit tokenizers and normalization only on training data. Keep test sets untouched until final evaluation. Record random seeds, model architecture, corpus hash, dependency versions, hyperparameters, and checkpoint hash. Compare against simple baselines. Watch for class imbalance, duplicate examples, label leakage, overfitting, and train/validation distribution mismatch. Falling training loss is not proof of useful generalization.

For character-level language modeling, report cross-entropy or perplexity on a held-out corpus. For classifiers, report confusion matrices, balanced accuracy, precision, recall, F1, and calibration. Use synthetic data to test model plumbing and known edge cases; do not extrapolate synthetic metrics to real-world cryptographic strength.

## Python engineering and safe application integration

Use virtual environments, pinned or bounded dependencies, type hints, structured logging, and automated tests. Keep secrets out of command-line arguments, logs, crash reports, source control, telemetry, and training corpora. Validate CSV/TXT encodings and headers; enforce file-size and archive path limits; reject ZIP path traversal; treat imported code as untrusted data. Static inspection should parse source without executing it. Review third-party licenses and dependencies before redistributing code.

The unified GUI catalogs Python modules and standalone entrypoint candidates across repositories. A path/name match is only a review lead. A script becomes an integrated feature only after dependency resolution, licensing review, security review, interface design, and tests. Unknown source programs remain view-only until approved.

## Defensive wallet data handling

A safe importer distinguishes public addresses, public keys, transaction identifiers, and secret fields by header and content. It can verify a user-supplied test vector locally and clear secret input from the interface immediately after use. Secret columns are excluded from training, reports, exports, and network requests. Public address lookups are read-only. The application never generates candidate keys for unknown addresses, scans candidate keys against balances, signs transactions, or transfers funds.

## Model limitations

The bundled CNN, GRU, Transformer, and hybrid classifier are compact educational models. They are not trained from proprietary ChatGPT weights and are not general-purpose assistants. The knowledge base is a curated reference corpus. Model outputs can be incomplete or wrong and should be checked against primary standards and test vectors. Cryptographic security comes from reviewed algorithms, correct implementations, and strong secret management—not neural-network prediction.
