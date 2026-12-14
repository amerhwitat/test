#!/usr/bin/env bash
set -euo pipefail
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m PyInstaller --noconfirm --clean --windowed --onefile --name ChimeraCryptoStudio --add-data 'sources.json:.' --add-data 'crypto_wallet_sources.json:.' --collect-all torch --collect-all coincurve main.py
