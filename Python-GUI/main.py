#!/usr/bin/env python3
"""Launch Chimera after generating the original app icon and generic avatars."""
try:
    from tools.generate_assets import main as generate_assets
    generate_assets()
except Exception:
    pass
from gui import main
if __name__ == "__main__":
    main()
