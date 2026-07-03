@echo off
cd /d %~dp0
call venv\Scripts\activate
streamlit run 06_dashboard_streamlit.py
pause
