@echo off
cd /d %~dp0
call venv\Scripts\activate
python 03_preparar_dataset.py
pause
