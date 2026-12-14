#!/usr/bin/env bash
set -euo pipefail
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pillow
python -m PyInstaller --noconfirm --clean --windowed --onefile --name ChimeraCryptoStudio --icon assets/icons/app.png --add-data 'assets:assets' --add-data 'sources.json:.' --add-data 'crypto_wallet_sources.json:.' --add-data 'knowledge_base:knowledge_base' --add-data 'data/training_corpus.txt:data' --add-data 'data/training_corpus_manifest.json:data' --collect-all torch --collect-all coincurve main.py
