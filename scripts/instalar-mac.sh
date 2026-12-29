#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

BASICO=0
if [[ "${1:-}" == "--basico" ]]; then
  BASICO=1
fi

echo "=================================================="
echo " Instalação - Ferramentas de imagem (macOS)"
echo "=================================================="
echo

testar_python() {
  local bin="$1"
  [[ -x "$bin" ]] || return 1
  "$bin" -c "import sys, venv, tkinter; assert (3, 10) <= sys.version_info[:2] <= (3, 13)" >/dev/null 2>&1
}

detectar_python() {
  local candidato

  if command -v brew >/dev/null 2>&1; then
    for ver in 3.13 3.12 3.11 3.10; do
      local prefix
      prefix="$(brew --prefix "python@${ver}" 2>/dev/null || true)"
      if [[ -n "$prefix" ]] && testar_python "${prefix}/bin/python${ver}"; then
        echo "${prefix}/bin/python${ver}"
        return 0
      fi
    done
  fi

  for cmd in python3.13 python3.12 python3.11 python3.10 python3; do
    candidato="$(command -v "$cmd" 2>/dev/null || true)"
    if [[ -n "$candidato" ]] && testar_python "$candidato"; then
      echo "$candidato"
      return 0
    fi
  done

  return 1
}

PYTHON_BIN="$(detectar_python || true)"

if [[ -z "$PYTHON_BIN" ]]; then
  if command -v brew >/dev/null 2>&1; then
    echo "Instalando Python 3.13 e Tkinter via Homebrew..."
    brew install python@3.13 python-tk@3.13
    PYTHON_BIN="$(brew --prefix python@3.13)/bin/python3.13"
  else
    echo "[ERRO] Python 3.10–3.13 com suporte ao Tkinter não encontrado."
    echo "Instale o Homebrew (https://brew.sh) e rode este script novamente,"
    echo "ou instale o Python 3.12/3.13 pelo site oficial: https://www.python.org/downloads/macos/"
    exit 1
  fi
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
    echo "Se quiser usar apenas a conversão WebP e remoção manual, rode:"
    echo "  bash scripts/instalar-mac.sh --basico"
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
