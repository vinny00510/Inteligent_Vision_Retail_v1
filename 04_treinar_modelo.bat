@echo off
cd /d %~dp0
call venv\Scripts\activate
python 04_treinar_modelo.py
pause
