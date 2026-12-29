@echo off
setlocal EnableExtensions EnableDelayedExpansion
chcp 65001 >nul

cd /d "%~dp0.."

set "BASICO=0"
if /I "%~1"=="--basico" set "BASICO=1"

echo ==================================================
echo  Instalacao - Ferramentas de imagem (Windows)
echo ==================================================
echo.

call :detectar_python
if not defined PYTHON_CMD (
    echo Python 3.10-3.13 nao encontrado.
    where winget >nul 2>&1
    if !errorlevel! equ 0 (
        echo Tentando instalar Python 3.12 via winget...
        winget install --id Python.Python.3.12 -e --source winget --accept-package-agreements --accept-source-agreements
        if !errorlevel! neq 0 (
            echo.
            echo [ERRO] Nao foi possivel instalar o Python automaticamente.
            echo Instale o Python 3.12 ou 3.13 em: https://www.python.org/downloads/windows/
            echo Marque "Add python.exe to PATH" e mantenha "Tcl/Tk and IDLE" habilitado.
            exit /b 1
        )
        call :detectar_python
    )
)

if not defined PYTHON_CMD (
    echo.
    echo [ERRO] Python nao encontrado.
    echo Instale o Python 3.12 ou 3.13 em: https://www.python.org/downloads/windows/
    echo Marque "Add python.exe to PATH" e mantenha "Tcl/Tk and IDLE" habilitado.
    echo Depois, feche e abra novamente o terminal e execute este script outra vez.
    exit /b 1
)

echo Usando Python: !PYTHON_CMD! !PYTHON_ARGS!
"!PYTHON_CMD!" !PYTHON_ARGS! --version

echo Verificando suporte ao Tkinter...
"!PYTHON_CMD!" !PYTHON_ARGS! -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo.
    echo [ERRO] O Tkinter nao esta disponivel nesta instalacao do Python.
    echo Reinstale o Python pelo site oficial python.org mantendo o componente "Tcl/Tk and IDLE" marcado.
    exit /b 1
)

if exist ".venv" (
    set "RECRIAR_VENV=0"
    if not exist ".venv\Scripts\python.exe" (
        echo Ambiente .venv existente parece ser de outro sistema operacional. Recriando...
        set "RECRIAR_VENV=1"
    ) else (
        ".venv\Scripts\python.exe" -c "import sys, tkinter" >nul 2>&1
        if errorlevel 1 (
            echo Ambiente .venv existente esta corrompido ou sem Tkinter. Recriando...
            set "RECRIAR_VENV=1"
        )
    )
    if "!RECRIAR_VENV!"=="1" (
        rmdir /s /q ".venv"
    )
)

if not exist ".venv\Scripts\python.exe" (
    echo Criando ambiente virtual .venv...
    "!PYTHON_CMD!" !PYTHON_ARGS! -m venv .venv
    if errorlevel 1 (
        echo [ERRO] Falha ao criar o ambiente virtual .venv.
        exit /b 1
    )
)

echo Atualizando pip...
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 (
    echo [ERRO] Falha ao atualizar o pip.
    exit /b 1
)

if "!BASICO!"=="1" (
    echo Instalando apenas Pillow - modo basico: conversao WebP e remocao manual...
    ".venv\Scripts\python.exe" -m pip install Pillow
    if errorlevel 1 (
        echo [ERRO] Falha ao instalar o Pillow.
        exit /b 1
    )
) else (
    echo Instalando dependencias de requirements.txt...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo [AVISO] Falha ao instalar todas as dependencias - provavelmente rembg/onnxruntime.
        echo Verifique se esta usando Python 3.10 a 3.13 64 bits.
        echo Se quiser usar apenas a conversao WebP e remocao manual, rode:
        echo   scripts\instalar-windows.bat --basico
        exit /b 1
    )
)

echo.
echo Validando instalacao...
".venv\Scripts\python.exe" -c "import tkinter, PIL; print('Tkinter e Pillow: OK')"
if errorlevel 1 (
    echo [ERRO] Falha ao validar Tkinter/Pillow.
    exit /b 1
)

if "!BASICO!"=="0" (
    ".venv\Scripts\python.exe" -c "from rembg import new_session, remove; print('rembg (modo automatico): OK')"
    if errorlevel 1 (
        echo [AVISO] rembg nao pode ser importado. O modo automatico pode nao funcionar.
    )
)

echo.
echo Instalacao concluida com sucesso!
echo Para abrir o aplicativo, execute: scripts\rodar-windows.bat
exit /b 0

:detectar_python
set "PYTHON_CMD="
set "PYTHON_ARGS="

for %%V in (3.13 3.12 3.11 3.10) do (
    py -%%V -c "import sys" >nul 2>&1
    if !errorlevel! equ 0 (
        set "PYTHON_CMD=py"
        set "PYTHON_ARGS=-%%V"
        exit /b 0
    )
)

py -3 -c "import sys" >nul 2>&1
if !errorlevel! equ 0 (
    set "PYTHON_CMD=py"
    set "PYTHON_ARGS=-3"
    exit /b 0
)

for %%P in (
    "%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    "%ProgramFiles%\Python313\python.exe"
    "%ProgramFiles%\Python312\python.exe"
    "%ProgramFiles%\Python311\python.exe"
    "%ProgramFiles%\Python310\python.exe"
) do (
    if exist %%P (
        %%P -c "import sys" >nul 2>&1
        if !errorlevel! equ 0 (
            set "PYTHON_CMD=%%~P"
            set "PYTHON_ARGS="
            exit /b 0
        )
    )
)

python -c "import sys" >nul 2>&1
if !errorlevel! equ 0 (
    set "PYTHON_CMD=python"
    set "PYTHON_ARGS="
    exit /b 0
)

exit /b 0
