# Python-GUI — Chimera Unified Python Research Studio

A unified Tkinter desktop application for the Python source inventory, crypto/wallet source catalog, local source collection, Bitcoin test-vector verification, address derivation, and synthetic 10-layer GRU research.

## GUI tabs
- **Repositories:** browse the indexed amerhwitat repositories and open GitHub pages.
- **Crypto Sources:** browse the crypto/wallet source index; external code is not executed automatically.
- **Collect Sources:** clone/update indexed repositories and copy Python/dependency files while preserving paths. Git and repository access are required; private repositories need local credentials.
- **CSV Audit:** verify user-supplied `private_key,address` test-vector rows; reports omit private-key values.
- **Address Derivation:** compressed/uncompressed Bitcoin P2PKH and native SegWit v0 P2WPKH.
- **10-Layer GRU:** optional PyTorch experiment using ephemeral synthetic weak-pattern and secure-random controls.
- JSON report export and RNN checkpoint output.

The uploaded research text contained incomplete/malformed snippets, not independent runnable modules. The implementation reconstructs the intended features and corrects missing identifiers, indentation and truncated expressions.

## Security scope
Use disposable test vectors only; never import keys controlling funds. Private-key values are processed in memory and are not included in reports. The RNN uses synthetic examples only. This app does not search for wallets, guess unknown secrets, or recover private keys.

## Run from source
```bash
python -m pip install -r requirements.txt
python main.py
```
Python 3.13+ recommended. Tkinter must be available.

## Build PyInstaller executables
Run the matching script on the target OS (PyInstaller does not cross-compile):
- Linux: `./build_linux.sh`
- Windows: `build_windows.bat`
- macOS: `./build_macos.sh`

The repository-level GitHub Actions workflow builds Linux, Windows `.exe`, and macOS artifacts on hosted runners and uploads them for 30 days. PyTorch is bundled for the GRU tab, so executables can be large.

## Inventory
`sources.json` is a 2026-12-05 snapshot of 17 repositories, not a guaranteed exhaustive/current scan. `crypto_wallet_sources.json` is a discovery index, not a safety guarantee. Refresh before relying on either.
