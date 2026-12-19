# Bitcoin Puzzle Challenge — Safe Public-Data Research Notes

## Scope and provenance

These notes summarize the user-supplied OCR extract of the PrivateKeys.pw page titled “~1000 BTC Bitcoin Challenge Transaction - Private Keys Directory”. The extract is dated 2024-04-05. It is a historical snapshot, not a live status feed. Values and claims below are attributed to that extract and have not been independently verified.

## Descriptive facts in the supplied snapshot

- The page describes a Bitcoin puzzle transaction created on 2015-01-15.
- The challenge is described as 256 numbered puzzle entries, each associated with an increasingly large bounded search-space category.
- The page reports a total prize of 988.498 BTC, 31.998 BTC won, and 956.5 BTC remaining at the time represented by the snapshot.
- The page labels the challenge “partially solved”.
- The extract reports that some early-numbered entries and selected later entries had been solved by the snapshot date.
- It describes historical movements of funds between puzzle-associated addresses and later small outgoing transactions used for comparisons.
- The page reports a 2023 prize increase for some unsolved entries.
- The extract names public blockchain history, public transaction metadata, and public-key/address validation as contextual research topics.

## Safe model tasks

The Smart Model may use these notes for:
- summarizing the challenge's historical timeline;
- classifying statements as historical claims, page-reported status, or independently verified public-chain observations;
- extracting non-secret metadata such as puzzle index, reported status, snapshot date, and reported aggregate prize totals;
- explaining Bitcoin address formats, public-key encodings, transaction fields, and blockchain confirmation concepts;
- checking the consistency of arithmetic and flagging OCR or source inconsistencies;
- producing uncertainty-aware reports that distinguish source claims from verified facts.

## Explicit exclusions

This dataset is not a key-search corpus. Do not use it to:
- generate, predict, rank, brute-force, recover, or test private keys or seed phrases;
- enumerate candidate secrets or search bounded private-key intervals;
- implement or invoke private-key cracking, GPU key search, BSGS, Pollard kangaroo, or equivalent secret-recovery workflows;
- train a model to map public addresses, public keys, balances, or puzzle labels to private-key material.

Private keys, WIFs, mnemonics, seed phrases, candidate secrets, and secret-bearing prediction files must remain excluded from training, inference targets, logs, and exports. Public blockchain analysis must remain read-only.

## Data-quality cautions

- The OCR extract contains malformed mathematical notation and apparent superscript/inequality transcription errors. Do not silently repair these as authoritative data.
- The page content is a 2024 snapshot; puzzle status, balances, and prize claims may have changed.
- “Unknown” in the source means the page did not display a value in the supplied extract; it does not establish that no public information exists.
- Reported balances and prizes are not interchangeable: a prize listing is not proof of current spendable funds.
- Treat all claims as unverified until corroborated by authoritative transaction data and independently checked sources.

## Suggested non-secret record schema

A safe research record may contain: `source_name`, `snapshot_date`, `puzzle_index`, `reported_status`, `reported_total_prize_btc`, `reported_claimed_btc`, `reported_remaining_btc`, `historical_event_date`, `event_summary`, `verification_status`, and `source_notes`.

Do not add private-key range endpoints, candidate keys, WIFs, seed material, or instructions for searching for them.
