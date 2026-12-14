# I/O Reverse-Engineering Workbench — Implementation Note

Date: 2026-12-15

## Supported workflow

1. Select a local CSV/TSV dataset with at least 12 examples and at least two columns.
2. Select the output/target column.
3. Train a bounded decision-tree surrogate using the remaining columns as input features.
4. Review held-out accuracy for classification, or MAE/R² for numeric regression.
5. Enter a JSON object using the input column names to predict an estimated output.

The model is in-memory for the current application session. It approximates observed tabular behavior; it does not decompile software, recover source code, or guarantee equivalence outside the observed data distribution.

## Source dataset inspection

The attached `python-btc.zip` contains `training_predictions.txt` with the documented structure:

`target_hex ; input_hex ; predicted_target_hex ; status`

Inspection of the actual records shows:
- `target_hex`: 256-bit, zero-padded private-key-like scalar values.
- `input_hex`: uncompressed elliptic-curve public-key encodings.
- `predicted_target_hex`: model-produced scalar-like predictions.
- `status`: a status field.

This is a public-key-to-private-key prediction dataset. It is excluded from all model training and inference. The corpus importer skips the filename, and the I/O workbench rejects the filename, sensitive key/public-key headers, elliptic-curve public-key encodings and 64-hex-character values.

## Validation and limitations

Automated tests cover a benign sensor/state mapping, the explicit training-predictions exclusion, sensitive headers and 256-bit hex rejection. The GitHub Actions workflow runs the full test suite and builds native executables on Windows, Linux and macOS runners. Build status must be checked in Actions; queued jobs are not successful builds.
