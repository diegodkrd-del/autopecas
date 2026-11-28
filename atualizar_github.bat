@echo off
chcp 65001 >nul
title Publicar Atualizacoes AUTOPECAS no GitHub Pages
echo ==================================================================
echo  1/2 Recompilando pacote estatico docs/ (52.441 veiculos)...
echo ==================================================================
set "UV_PY=%APPDATA%\uv\python\cpython-3.11.17-windows-x86_64-none\python.exe"
if exist "%UV_PY%" (
    "%UV_PY%" "%~dp0backend\build_github_pages.py"
) else (
    python "%~dp0backend\build_github_pages.py"
)

echo ==================================================================
echo  2/2 Enviando para https://diegodkrd-del.github.io/autopecas/ ...
echo ==================================================================
cd /d "%~dp0"
git add .
git commit -m "Atualizacao de layout e catalogo AUTOPECAS"
git push origin main
echo.
echo [CONCLUIDO] Em ~45 segundos o site publico estara atualizado!
pause
