@echo off
setlocal EnableExtensions
chcp 65001 >nul

cd /d "%~dp0.."

if not exist ".venv\Scripts\python.exe" (
    echo Ambiente virtual nao encontrado. Iniciando instalacao...
    call "%~dp0instalar-windows.bat"
    if errorlevel 1 (
        echo.
        echo Nao foi possivel concluir a instalacao.
        pause
        exit /b 1
    )
)

set "PYTHONUTF8=1"
".venv\Scripts\python.exe" main.py
if errorlevel 1 (
    echo.
    echo O aplicativo encerrou com erro.
    pause
    exit /b 1
)
