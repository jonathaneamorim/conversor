#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

BASICO=0
if [[ "${1:-}" == "--basico" ]]; then
  BASICO=1
fi

echo "=================================================="
echo " Instalação - Ferramentas de imagem (Linux)"
echo "=================================================="
echo

executar_como_root() {
  if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    "$@"
  elif command -v sudo >/dev/null 2>&1; then
    sudo "$@"
  else
    echo "[ERRO] É necessário permissão de administrador (sudo) para instalar pacotes do sistema."
    exit 1
  fi
}

testar_python() {
  local bin="$1"
  [[ -x "$bin" ]] || return 1
  "$bin" -c "import sys, venv, tkinter" >/dev/null 2>&1
}

detectar_python() {
  local candidato
  for cmd in python3.13 python3.12 python3.11 python3.10 python3; do
    candidato="$(command -v "$cmd" 2>/dev/null || true)"
    if [[ -n "$candidato" ]] && testar_python "$candidato"; then
      echo "$candidato"
      return 0
    fi
  done
  return 1
}

instalar_pacotes_sistema() {
  echo "Instalando Python, Tkinter e suporte a venv pelo gerenciador de pacotes..."
  if command -v apt-get >/dev/null 2>&1; then
    executar_como_root apt-get update
    executar_como_root apt-get install -y python3 python3-tk python3-venv
  elif command -v dnf >/dev/null 2>&1; then
    executar_como_root dnf install -y python3 python3-tkinter
  elif command -v pacman >/dev/null 2>&1; then
    executar_como_root pacman -Sy --noconfirm python tk
  elif command -v zypper >/dev/null 2>&1; then
    executar_como_root zypper install -y python3 python3-tk
  else
    echo "[ERRO] Gerenciador de pacotes não reconhecido."
    echo "Instale manualmente: python3, tkinter (python3-tk) e venv (python3-venv)."
    exit 1
  fi
}

PYTHON_BIN="$(detectar_python || true)"

if [[ -z "$PYTHON_BIN" ]]; then
  instalar_pacotes_sistema
  PYTHON_BIN="$(detectar_python || true)"
fi

if [[ -z "$PYTHON_BIN" ]]; then
  echo "[ERRO] Não foi possível encontrar um Python 3 funcional com venv e Tkinter."
  exit 1
fi

echo "Usando Python: $PYTHON_BIN"
"$PYTHON_BIN" --version

if [[ -d ".venv" ]]; then
  if [[ ! -x ".venv/bin/python" ]] || ! ".venv/bin/python" -c "import sys, tkinter" >/dev/null 2>&1; then
    echo "Ambiente .venv existente é incompatível ou está corrompido. Recriando..."
    rm -rf ".venv"
  fi
fi

if [[ ! -x ".venv/bin/python" ]]; then
  echo "Criando ambiente virtual (.venv)..."
  "$PYTHON_BIN" -m venv .venv
fi

echo "Atualizando pip..."
.venv/bin/python -m pip install --upgrade pip

if [[ "$BASICO" -eq 1 ]]; then
  echo "Instalando apenas Pillow (modo básico: conversão WebP e remoção manual)..."
  .venv/bin/python -m pip install Pillow
else
  echo "Instalando dependências de requirements.txt..."
  if ! .venv/bin/python -m pip install -r requirements.txt; then
    echo
    echo "[AVISO] Falha ao instalar todas as dependências (provavelmente rembg/onnxruntime)."
    echo "Verifique se a versão do Python é compatível (3.10 a 3.13)."
    echo "Se quiser usar apenas a conversão WebP e remoção manual, rode:"
    echo "  bash scripts/instalar-linux.sh --basico"
    exit 1
  fi
fi

echo
echo "Validando instalação..."
.venv/bin/python -c "import tkinter, PIL; print('Tkinter e Pillow: OK')"

if [[ "$BASICO" -eq 0 ]]; then
  .venv/bin/python -c "from rembg import new_session, remove; print('rembg (modo automático): OK')" \
    || echo "[AVISO] rembg não pôde ser importado. O modo automático pode não funcionar."
fi

echo
echo "Instalação concluída com sucesso!"
echo "Para abrir o aplicativo, execute: bash scripts/rodar.sh"
