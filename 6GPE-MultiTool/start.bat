@echo off
setlocal EnableExtensions
cd /d "%~dp0"

python -m pip install -r requirements.txt
python matrix.py
timeout /t 2
python 6gpe.py
