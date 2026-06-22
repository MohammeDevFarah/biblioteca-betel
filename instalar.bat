@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo ============================================================
echo   Biblioteca Betel - Instalação de Dependências
echo ============================================================
echo.

:: Tenta usar uv (já instalado no sistema)
where uv >nul 2>&1
if %errorlevel% equ 0 (
    echo [uv] Criando ambiente virtual...
    uv venv .venv --python 3.14
    echo.
    echo [uv] Instalando dependências...
    uv pip install customtkinter bcrypt matplotlib Pillow --python .venv\Scripts\python.exe
    goto :sucesso
)

:: Fallback: pip normal
python -m pip install customtkinter bcrypt matplotlib Pillow
if %errorlevel% neq 0 (
    echo [ERRO] Instale Python 3.13+ em python.org
    pause
    exit /b 1
)

:sucesso
echo.
echo ============================================================
echo   [SUCESSO] Dependências instaladas!
echo   Execute iniciar.bat para abrir a aplicação.
echo ============================================================
echo.
pause
