# Imported legacy source archive

The original historical ZIP payload is not present in this source checkout. `ATTACHMENT_IMPORT_MANIFEST.json` records filenames from `python-btc.zip` only. To import the actual source contents, use the GUI's **Python Sources → Import ZIP** action with the original archive. Python scripts are view/export-only and never executed by the application. TXT files are sanitized before local storage and export; raw address/key/prediction datasets are not committed.
