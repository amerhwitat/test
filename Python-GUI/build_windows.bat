@echo off
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pillow
python -c "from PIL import Image; Image.open('assets/icons/app.png').save('assets/icons/app.ico', format='ICO', sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])"
python -m PyInstaller --noconfirm --clean --windowed --onefile --name ChimeraCryptoStudio --icon assets\icons\app.ico --add-data "assets;assets" --add-data "sources.json;." --add-data "crypto_wallet_sources.json;." --add-data "knowledge_base;knowledge_base" --add-data "data\\training_corpus.txt;data" --add-data "data\\training_corpus_manifest.json;data" --collect-all torch --collect-all coincurve main.py
