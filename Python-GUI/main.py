#!/usr/bin/env python3
"""Launch the branded Chimera Python-GUI desktop application."""
try:
    from tools.generate_assets import main as generate_assets
    generate_assets()
except Exception:
    pass

import os
from pathlib import Path
os.environ["CHIMERA_GUI_APP_ICON"] = str(
    Path(__file__).resolve().parent / "assets" / "icons" / "chimera.png"
)

import gui
from ui_enhancements import install
install(gui.App, gui)
if __name__ == "__main__":
    gui.main()
