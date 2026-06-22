@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo ============================================================
echo   Biblioteca Betel - Gerando Executavel Windows (.exe)
echo ============================================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [ERRO] Ambiente virtual nao encontrado.
    echo Execute instalar.bat primeiro.
    pause
    exit /b 1
)

echo Instalando PyInstaller...
uv pip install pyinstaller --python .venv\Scripts\python.exe

echo.
echo Gerando executavel...
.venv\Scripts\python.exe -m PyInstaller biblioteca_betel.spec --clean --noconfirm

if %errorlevel% neq 0 (
    echo [ERRO] Falha ao gerar executavel.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo   [SUCESSO] Executavel gerado em: dist\BibliotecaBetel.exe
echo ============================================================
echo.
echo Para distribuir, copie a pasta completa 'dist_pacote\'
echo que sera criada agora...
echo.

:: Cria pacote de distribuicao
if exist "dist_pacote" rmdir /s /q "dist_pacote"
mkdir "dist_pacote\BibliotecaBetel"
copy "dist\BibliotecaBetel.exe" "dist_pacote\BibliotecaBetel\"
mkdir "dist_pacote\BibliotecaBetel\database"
mkdir "dist_pacote\BibliotecaBetel\logs"
mkdir "dist_pacote\BibliotecaBetel\backups"
xcopy "IMG" "dist_pacote\BibliotecaBetel\IMG\" /E /Q

echo Pacote criado em: dist_pacote\BibliotecaBetel\
echo.
pause
