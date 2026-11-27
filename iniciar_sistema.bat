@echo off
chcp 65001 >nul
title AutoEncyclo B2B - Enciclopedia de Veiculos e Autopecas
echo ==================================================================
echo  Iniciando AutoEncyclo B2B (2000-2027) em http://127.0.0.1:8765
echo ==================================================================
set "UV_PY=%APPDATA%\uv\python\cpython-3.11.17-windows-x86_64-none\python.exe"
if exist "%UV_PY%" (
    start "" http://127.0.0.1:8765
    "%UV_PY%" "%~dp0backend\server.py"
) else (
    start "" http://127.0.0.1:8765
    python "%~dp0backend\server.py"
)
pause
