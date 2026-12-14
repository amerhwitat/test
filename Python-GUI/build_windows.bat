@echo off
setlocal
cd /d "%~dp0"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python build_all.py --platform windows --train --epochs 5 --samples-per-class 1024
if errorlevel 1 exit /b %errorlevel%
echo Windows executable and release ZIP are in dist\
endlocal
