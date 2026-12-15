# Attachment integration notes

The historical attachment manifest identifies `python-btc.zip` as 31 entries: 22 Python scripts and 9 TXT files. The original ZIP bytes and source contents are not available in the current conversation or Library and are not present in the repository checkout. The manifest therefore records filenames only; it is not a substitute for the source archive.

The GUI supports Python Sources → Import ZIP. Imported Python scripts are view/export-only and are never executed. TXT files are sanitized before local storage; private-key-like hex, WIF-like strings, address dumps, and candidate/prediction records are excluded from training and redistribution. To include the actual 22 scripts in the packaged source catalog, the original ZIP must be re-uploaded.

A repository-wide scan on 2026-12-15 indexed 1,353 Python files across 17 repositories and flagged 81 path-based entrypoint candidates. Candidate flags require manual review; they do not indicate a program is integrated or safe to execute.
