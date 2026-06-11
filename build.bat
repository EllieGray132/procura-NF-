@echo off
chcp 65001 > nul
setlocal

title Build Procura NF - Executável Final

echo ==========================================
echo 🚀 Build do executável - Procura NF
echo ==========================================

echo.
echo [1/3] Verificando Python...
py --version
if errorlevel 1 (
    echo ❌ Python não encontrado
    pause
    exit /b 1
)

echo.
echo [2/3] Limpando builds anteriores...
rmdir /s /q build dist 2>nul
del "Procura NF.spec" 2>nul

REM Ícone
set "ICON_OPTION="
if exist "icon.ico" (
    set "ICON_OPTION=--icon=icon.ico"
    echo ✅ Ícone personalizado ativado
)

echo.
echo [3/3] Compilando executável...

py -m PyInstaller --onedir --noconsole --name "Procura NF" %ICON_OPTION% --hidden-import=customtkinter --hidden-import=PIL --collect-all customtkinter --collect-all PIL main.py

echo.
if exist "dist\Procura NF\Procura NF.exe" (
    echo ✅ SUCESSO!
    echo.
    echo 📍 Executável criado em:
    echo %CD%\dist\Procura NF\Procura NF.exe
) else (
    echo ❌ FALHA NA COMPILAÇÃO
)

pause