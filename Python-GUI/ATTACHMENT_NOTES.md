# Attachment integration notes

Latest attachment: `python-btc.zip` (31 entries: 22 Python scripts and 9 TXT files).

The complete integrated package includes the 22 scripts under the legacy source catalog for view/export only. The 9 TXT files retain their names but are represented by sanitized redaction summaries because they contain public address lists, public-key dumps, key-like hex values, and candidate/prediction records. These datasets are not generative model targets and are not redistributed raw.

The application now has a Python Sources tab with a safe ZIP import option. Imported .py files are never executed. Imported TXT files are redacted before local storage. The app includes a curated technical knowledge base and trains character-level CNN/GRU text models plus synthetic-only CNN/GRU sequence classifiers.

A native Windows executable is produced by `build_all.py` on a Windows GitHub Actions runner. A queued/running workflow is not a completed executable build; download links should be shared only after the workflow succeeds and uploads its artifact.
