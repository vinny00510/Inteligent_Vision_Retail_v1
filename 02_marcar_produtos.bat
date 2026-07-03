@echo off
cd /d %~dp0
call venv\Scripts\activate
python 02_marcar_produtos.py
pause
