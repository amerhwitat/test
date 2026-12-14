# Python-GUI

A standard-library Tkinter GUI and source inventory for Python code found in the default branches of repositories accessible to the connected GitHub account.

## Run the catalog GUI

```bash
python3.14 main.py
```

Tkinter must be installed with the interpreter. The GUI browses the inventory and opens source repositories; it does not execute arbitrary repository code.

## Collect source files locally

The connected GitHub interface can inventory repository trees, but it cannot bulk-checkout all source files into this destination. Use the included local collection workflow from a checkout of this directory:

```bash
python3.14 collect_convert.py
```

This requires Git and access to the listed GitHub repositories (private repositories require working local Git credentials). It copies Python source and common dependency/build metadata into `collected/<repository>/`, preserving paths and project boundaries.

Optional migration and syntax check:

```bash
python3.14 -m pip install pyupgrade
python3.14 collect_convert.py --convert --compile-check
```

Use `--repo REPO_NAME` to process selected repositories, repeatable, and `--refresh` to discard previous local collection/work clones before starting. Results are written to `collection-report.json`.

**Important:** pyupgrade performs syntax-level modernization; it does not port APIs, native extensions, dependencies, or runtime behavior. A successful compile check is not a runtime test. Review each project's license and dependencies, then run its own tests. Do not merge unrelated modules into a monolithic Python file; keep the GUI as a unified launcher/catalog over preserved projects.

## Inventory status

The inventory was generated from recursive Git trees on 2026-12-05. It counts `.py` files and common dependency/build metadata files in 17 accessible repositories. See `sources.json`. Refresh it before relying on it as exhaustive.

## Compatibility policy

The GUI itself targets Python >=3.14 and uses only the standard library. No compatibility claim is made for the inventoried projects until each is ported and tested.

## Crypto & Wallet subset

Run the focused source launcher:

```bash
python3.14 crypto_wallet_gui.py
```

It uses `crypto_wallet_sources.json` to index discovered Python candidates, opens their GitHub source, and can launch a collected local copy after a confirmation prompt. Run `collect_convert.py` first; the launcher does not download or copy sources itself. The index is a discovery list, not a verified exhaustive set. Review every source before execution. Never provide seed phrases or private keys to this GUI.


## Program Workbench GUI and PyInstaller

The new program_hub.py provides a unified desktop GUI for discovered standalone Python entry points across the repository inventory. It includes repository/program filtering, source preview, GitHub links, argument entry, execution output, stop control, and minimize/maximize/restore buttons. The hub runs only collected local sources and asks for confirmation before execution. Credential cracking/private-key guessing paths are marked restricted and blocked.

Scan collected repositories for __main__ guards and GUI/CLI imports:

```bash
python3.14 scan_entrypoints.py --root collected --output entrypoints.generated.json
python3.14 program_hub.py
```

Build the hub as a platform-native executable:

```bash
python3.14 -m pip install -r requirements-build.txt
pyinstaller --clean --noconfirm --onefile --windowed --name Python-GUI \
  --add-data "programs.json:." \
  --add-data "entrypoints.generated.json:." \
  --add-data "collected:collected" \
  program_hub.py
```

Use a semicolon rather than a colon as PyInstaller's --add-data separator on Windows. PyInstaller builds are OS-specific; CI builds Windows, macOS and Linux separately and uploads one artifact per platform.

The executable is a GUI workbench containing the collected source tree. It is not a claim that every discovered script has been converted into a separately dependency-complete executable. A selected program may require third-party packages, native tools, credentials, hardware, or OS permissions not included in the hub. Review its per-repository requirements before running. Use separate per-application PyInstaller specs for independently distributable apps.


See [REPOSITORY_GUI_ARTIFACT_MATRIX.md](REPOSITORY_GUI_ARTIFACT_MATRIX.md) for the 17-repository GUI and build inventory.
