@echo off
title Sistema de Estoque - Autopeças
cd /d "%~dp0"

echo Iniciando Backend FastAPI (Producao)...
start "Backend FastAPI" cmd /k "venv\Scripts\activate && uvicorn backend.main:app --host 127.0.0.1 --port 8000"

timeout /t 3 /nobreak >nul

echo Iniciando Frontend Streamlit (Rede Local)...
start "Frontend Streamlit" cmd /k "venv\Scripts\activate && streamlit run frontend/app.py --server.address 0.0.0.0 --server.port 8501 --server.headless true"

echo Sistema iniciado! Acesse http://%COMPUTERNAME%:8501 na rede local.
pause