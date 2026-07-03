@echo off
cd /d %~dp0
call venv\Scripts\activate
set /p IMG=Digite o caminho da imagem. Ex: fotos_teste\teste_001.jpg: 
python 05_detectar_prateleira.py --imagem %IMG%
pause
