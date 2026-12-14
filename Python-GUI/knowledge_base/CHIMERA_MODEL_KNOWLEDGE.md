# Chimera Model Knowledge Base

**Provenance:** Assistant-authored curated technical notes prepared for this application on 2026-12-15. This is not ChatGPT's proprietary training corpus, model weights, or a live-web research export.

## Python application architecture

Separate a desktop application into presentation, domain logic, persistence and external-service adapters. GUI callbacks should validate input and delegate work to testable functions. Keep long-running tasks off the UI thread; report progress through the toolkit's supported event or queue mechanism. Do not update widgets directly from background threads unless the GUI toolkit explicitly supports it.

Use type hints, narrow functions, explicit error handling and dependency injection. For imports, enforce file-size limits, validate schemas, reject path traversal and write exports atomically. Never execute imported Python files merely to inspect their capabilities; static parsing and view-only browsing are safer defaults.

## Machine-learning training and evaluation

Document dataset provenance, preprocessing, exclusions, redactions, random seeds, software versions, hyperparameters and checkpoint hashes. Keep raw data separate from normalized training data. Training loss measures fit to the training objective; it does not establish usefulness, safety or generalization.

Use held-out validation data. For classifiers, report confusion matrix, precision, recall, F1 and balanced accuracy in addition to accuracy. Accuracy can conceal poor minority-class performance. Repeat evaluation across seeds when practical. Synthetic test data is useful for controlled experiments, but synthetic-only scores do not establish performance on real systems. A detector may learn artifacts of its synthetic generator rather than the intended underlying property.

A checkpoint should record its architecture version, vocabulary/tokenizer, training configuration, corpus manifest and evaluation report. Load only trusted local checkpoints and validate expected tensor shapes. Do not load untrusted serialized model files.

## Cryptography and wallet software

A public key is intended to be shared; a private key is secret. Never log, upload, guess, reconstruct or train on private keys, seed phrases or wallet credentials. A wallet address is an encoded identifier derived through protocol-specific operations; it is not an encrypted private key.

Bitcoin legacy address forms use Base58Check. SegWit addresses use Bech32 or Bech32m depending on witness version. Validation must check the human-readable prefix, character set, checksum, witness version and witness-program length. A string that resembles an address is not necessarily valid. ScriptPubKey derivation must respect the address type and network.

Public-key parsing should validate encoding and curve membership with a maintained cryptographic library. Public keys and transaction data do not reveal their corresponding private keys. Private-key generation requires a cryptographically secure random-number generator and correct scalar-range checks. Do not use timestamps, ordinary pseudorandom generators, repeated byte patterns or model predictions as secret material.

A weak-randomness detector can flag statistical anomalies only within the distributions on which it was trained and evaluated. It cannot prove that a key is safe or unsafe, and it cannot recover private keys from addresses.

## Blockchain public-data auditing

Distinguish confirmed chain data, mempool observations, cached values and unavailable responses. A displayed balance is based on the queried chain view and may be delayed or incomplete. Public explorer APIs are untrusted external input: apply timeouts, bounded retries, JSON schema checks and numeric-range validation. Display the data source and observation time.

Never send private keys, seed phrases, wallet files or authentication secrets to a block explorer. Bulk address queries can reveal user interests and wallet relationships to the API provider; explain privacy implications before use.

## Secure engineering and GUI quality

Use least privilege, secure defaults, explicit consent for network access and clear separation between read-only inspection and state-changing operations. Do not silently sign, broadcast, sweep funds or export secrets. Mask sensitive values and exclude them from logs, crash reports and telemetry.

Keep the interface responsive, accessible and keyboard navigable. Use clear labels, predictable focus behavior, inline validation and non-blocking progress. Confirm destructive actions and provide reversible operations where possible. Errors should explain the failed operation without exposing secrets.

## Dataset governance

Exclude credentials, private keys, seed phrases and personal data without a lawful basis. Redact secrets before corpus assembly and record counts without retaining matched values. Keep an exclusion manifest for auditability. Do not describe a small local model as a general-purpose assistant; document its narrow task, limitations and known failure modes.
