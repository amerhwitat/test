#!/usr/bin/env python3
"""Launch the branded Chimera Python-GUI desktop application."""
try:
    from tools.generate_assets import main as generate_assets
    generate_assets()
except Exception:
    pass

import importlib
import json
import os
import sys
from pathlib import Path
os.environ["CHIMERA_GUI_APP_ICON"] = str(
    Path(__file__).resolve().parent / "assets" / "icons" / "chimera.png"
)

import gui
from ui_enhancements import install
install(gui.App, gui)

def self_test():
    resource_root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    required = [
        "assets/icons/chimera.ico",
        "assets/icons/brain.png",
        "assets/icons/library-folder.png",
        "assets/avatars/avatar-researcher.png",
        "knowledge_base/CHIMERA_MODEL_KNOWLEDGE.md",
        "knowledge_base/EXPANDED_CRYPTO_ML_CURRICULUM.md",
        "data/repository_python_inventory.json",
        "data/training_corpus.txt",
    ]
    missing = [name for name in required if not (resource_root / name).is_file()]
    modules = [
        "core", "bulk_audit", "imported_tools", "training", "smart_model",
        "train_smart_model", "io_workbench", "learning_hub", "wallet_explorer",
        "wallet_dataset", "wallet_source_audit", "wallet_recovery",
        "ui_enhancements", "tools.repo_python_inventory",
    ]
    import_errors = {}
    for name in modules:
        try:
            importlib.import_module(name)
        except Exception as exc:
            import_errors[name] = str(exc)
    report = {
        "application": "ChimeraPythonGUI",
        "status": "passed" if not missing and not import_errors else "failed",
        "required_resources": required,
        "missing_resources": missing,
        "module_imports": modules,
        "module_import_errors": import_errors,
    }
    Path.cwd().joinpath("chimera-python-gui-selftest.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    return 0 if report["status"] == "passed" else 1

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        raise SystemExit(self_test())
    gui.main()
