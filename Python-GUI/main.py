#!/usr/bin/env python3
"""Launch the branded Chimera Python-GUI desktop application."""
try:
    from tools.generate_assets import main as generate_assets
    generate_assets()
except Exception:
    # GUI startup retains a text-only fallback if optional artwork dependencies fail.
    pass

from gui import main

if __name__ == "__main__":
    main()
