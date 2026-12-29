#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

if [[ ! -x ".venv/bin/python" ]]; then
  echo "Ambiente virtual não encontrado. Iniciando instalação..."
  case "$(uname -s)" in
    Darwin)
      bash "$SCRIPT_DIR/instalar-mac.sh"
      ;;
    Linux)
      bash "$SCRIPT_DIR/instalar-linux.sh"
      ;;
    *)
      echo "[ERRO] Sistema operacional não suportado por este script: $(uname -s)"
      exit 1
      ;;
  esac
fi

export PYTHONUTF8=1
exec "$ROOT_DIR/.venv/bin/python" "$ROOT_DIR/main.py"
