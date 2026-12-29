# Ferramentas de imagem

Aplicativo de desktop em Python com duas abas independentes:

- **Conversão para WebP:** converte JPG e PNG em lote, com qualidade ajustável de 0 a 100. O formato de entrada é detectado pelo conteúdo do arquivo.
- **Remoção de fundo:** abre JPG, PNG ou WebP e permite marcar áreas arrastando o mouse. No modo **Automático**, o modelo remove o fundo nas áreas marcadas ou na imagem inteira se não houver marcações. No modo **Manual**, o app apaga tudo dentro das áreas marcadas.

A remoção de fundo mantém a extensão original. PNG e WebP preservam a transparência; em JPG/JPEG, as áreas removidas ficam brancas. Os originais não são sobrescritos. Ao trocar de aba, o app limpa os arquivos selecionados, a prévia e as áreas marcadas.

## Requisitos

- Python **3.10 a 3.13** com suporte ao **Tkinter** (recomendado para compatibilidade com `rembg`/`onnxruntime`).
- Crie o ambiente virtual (`.venv`) em cada máquina — nunca copie a pasta `.venv` de outro sistema operacional.

## Instalação e execução rápida (recomendado)

Os scripts da pasta `scripts/` verificam/instalam o Python e o Tkinter quando necessário, criam (ou recriam) a `.venv`, instalam as dependências de `requirements.txt` e validam tudo automaticamente.

### Windows

1. **Instalar dependências:** dê um duplo clique em `scripts\instalar-windows.bat` ou execute no PowerShell / Prompt de Comando na pasta do projeto:

   ```powershell
   .\scripts\instalar-windows.bat
   ```

   > Se o Python não estiver instalado, o script tenta instalar o Python 3.12 automaticamente via `winget`. Caso prefira instalar manualmente, baixe em [python.org](https://www.python.org/downloads/windows/) marcando **Add python.exe to PATH** e mantendo **Tcl/Tk and IDLE** habilitado.

2. **Rodar o aplicativo:** dê um duplo clique em `scripts\rodar-windows.bat` ou execute:

   ```powershell
   .\scripts\rodar-windows.bat
   ```

### macOS

1. **Instalar dependências:** no Terminal, na pasta do projeto, execute:

   ```bash
   bash scripts/instalar-mac.sh
   ```

   > Se o Homebrew estiver instalado e faltar Python 3.10–3.13 com Tkinter, o script instala `python@3.13` e `python-tk@3.13` automaticamente.

2. **Rodar o aplicativo:**

   ```bash
   bash scripts/rodar.sh
   ```

### Linux

1. **Instalar dependências:** no terminal, na pasta do projeto, execute:

   ```bash
   bash scripts/instalar-linux.sh
   ```

   > O script detecta automaticamente `apt-get` (Ubuntu/Debian), `dnf` (Fedora), `pacman` (Arch) ou `zypper` (openSUSE) para instalar Python, Tkinter e `venv` se estiverem faltando. O aplicativo precisa de uma sessão gráfica.

2. **Rodar o aplicativo:**

   ```bash
   bash scripts/rodar.sh
   ```

> **Modo básico (sem `rembg`):** se você só precisar da conversão para WebP e da remoção manual (ou se a instalação do `onnxruntime` falhar na sua máquina), passe `--basico` ao script de instalação:
> - Windows: `.\scripts\instalar-windows.bat --basico`
> - macOS: `bash scripts/instalar-mac.sh --basico`
> - Linux: `bash scripts/instalar-linux.sh --basico`

## Instalação manual (alternativa)

Caso prefira configurar sem os scripts, execute os comandos na pasta raiz do projeto (onde ficam `main.py` e `requirements.txt`):

### Windows — PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### macOS — Homebrew

```bash
brew install python@3.13 python-tk@3.13
"$(brew --prefix python@3.13)/bin/python3.13" -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

### Linux — Ubuntu / Debian

```bash
sudo apt update
sudo apt install -y python3 python3-tk python3-venv
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

## Primeiro uso da remoção automática

Na primeira execução do modo **Automático**, o `rembg` baixa o modelo `u2net` (~168 MB). É preciso ter acesso à internet nessa etapa. Depois do download, todo o processamento roda localmente, sem enviar suas imagens a nenhum serviço externo.

## Solução de problemas

- **`No module named '_tkinter'`**: instale o suporte ao Tkinter para a mesma versão do Python usada para criar a `.venv` e rode o script de instalação novamente.
- **`No module named 'PIL'`**: execute o script de instalação do seu sistema operacional para instalar o Pillow dentro da `.venv`.
- **Aviso “Instale o modo automático”**: o app não conseguiu importar o `rembg`. Verifique se a instalação completa foi executada sem `--basico` e teste com:
  - Windows: `.\.venv\Scripts\python.exe -c "from rembg import new_session, remove; print('rembg OK')"`
  - macOS / Linux: `.venv/bin/python -c "from rembg import new_session, remove; print('rembg OK')"`
- **`No matching distribution found` para `onnxruntime`**: o `onnxruntime` depende de Python **3.10 a 3.13** (64 bits). Instale uma dessas versões e rode o script de instalação novamente (ele recria a `.venv` automaticamente).
- **Erro de `.venv` copiada de outro sistema**: os scripts detectam automaticamente quando `.venv` pertence a outro sistema operacional e a recriam.

## Estrutura do projeto

```text
.
├── main.py                       # Ponto de entrada
├── requirements.txt              # Dependências Python
├── interface/                    # Janela principal e abas
├── servicos/                     # Conversão, remoção e utilitários de imagem
└── scripts/
    ├── instalar-windows.bat      # Instalação no Windows
    ├── rodar-windows.bat         # Execução no Windows
    ├── instalar-mac.sh           # Instalação no macOS
    ├── instalar-linux.sh         # Instalação no Linux
    └── rodar.sh                  # Execução no macOS e Linux
```
