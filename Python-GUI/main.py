#!/usr/bin/env python3
"""Launch the branded Chimera Python-GUI desktop application."""
try:
    from tools.generate_assets import main as generate_assets
    generate_assets()
except Exception:
    # GUI startup retains a text-only fallback if optional artwork dependencies fail.
    pass

import os
from pathlib import Path

# Explicitly bind the desktop/taskbar icon to the Chimera application artwork.
os.environ["CHIMERA_GUI_APP_ICON"] = str(
    Path(__file__).resolve().parent / "assets" / "icons" / "chimera.png"
)

from gui import main

if __name__ == "__main__":
    main()
