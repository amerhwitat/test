#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python build_all.py --platform macos --train --epochs 5 --samples-per-class 1024
