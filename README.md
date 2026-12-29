# Ferramentas de imagem

Aplicativo de desktop em Python com duas abas independentes:

- **Conversão para WebP:** converte JPG e PNG em lote, com qualidade ajustável de 0 a 100. O formato de entrada é detectado pelo conteúdo do arquivo.
- **Remoção de fundo:** abre JPG, PNG ou WebP e permite marcar áreas arrastando o mouse. No modo **Automático**, o modelo remove o fundo nas áreas marcadas ou na imagem inteira se não houver marcações. No modo **Manual**, o app apaga tudo dentro das áreas marcadas.

A remoção de fundo mantém a extensão original. PNG e WebP preservam a transparência; em JPG/JPEG, as áreas removidas ficam brancas. Os originais não são sobrescritos. Ao trocar de aba, o app limpa os arquivos selecionados, a prévia e as áreas marcadas.

## Instalação

Baixe ou copie a pasta completa do projeto. Execute os comandos na pasta que contém `main.py` e `requirements.txt`. Crie um ambiente virtual (`.venv`) em cada máquina: não copie a `.venv` de outro computador.

O `requirements.txt` deve conter:

```text
Pillow
rembg[cpu]
```

### macOS — Homebrew

Se você já usa o Python 3.13 do Homebrew, não precisa trocar de versão. Instale o suporte ao Tkinter correspondente:

```bash
brew install python@3.13 python-tk@3.13
```

Na pasta do projeto, crie o ambiente virtual, teste o Tkinter e instale as dependências:

```bash
"$(brew --prefix)/bin/python3.13" -m venv .venv
.venv/bin/python -m tkinter
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

O teste do Tkinter abre uma janela. Feche-a para continuar. Para abrir o app nas próximas vezes, execute `.venv/bin/python main.py`. Se você já tem um atalho apontando para esse comando na pasta do projeto, não precisa alterá-lo.

### Windows — PowerShell

Instale o Python pelo [python.org](https://www.python.org/downloads/windows/). Se usar o instalador tradicional, mantenha o componente **Tcl/Tk and IDLE** habilitado.

Abra o PowerShell na pasta do projeto e execute:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m tkinter
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Feche a janela de teste do Tkinter para continuar. Se o comando `py` não estiver disponível, tente `python -m venv .venv`. Não é necessário ativar o ambiente virtual nem alterar a política de execução do PowerShell.

### Linux — Ubuntu ou Debian

Instale o Python, o Tkinter e o suporte a ambientes virtuais:

```bash
sudo apt update
sudo apt install python3 python3-tk python3-venv
```

Na pasta do projeto:

```bash
python3 -m venv .venv
.venv/bin/python -m tkinter
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

Feche a janela de teste do Tkinter para continuar. Em outras distribuições, instale os pacotes equivalentes pelo gerenciador de pacotes do sistema. O aplicativo precisa de uma sessão gráfica.

## Primeiro uso da remoção automática

Na primeira execução do modo **Automático**, o `rembg` baixa o modelo de remoção de fundo. É preciso ter internet nessa etapa. Depois do download, o processamento roda localmente, sem enviar suas imagens a um serviço externo.

A conversão para WebP e a remoção manual não dependem do `rembg`. Se a instalação completa falhar, você pode instalar apenas o Pillow e usar essas duas funções:

| Sistema | Comando |
|---|---|
| macOS / Linux | `.venv/bin/python -m pip install Pillow` |
| Windows | `.\.venv\Scripts\python.exe -m pip install Pillow` |

## Solução de problemas

- **`No module named '_tkinter'`**: instale o suporte ao Tkinter para a mesma versão do Python usada para criar a `.venv`. Confirme com `-m tkinter` antes de abrir o app.
- **`No module named 'PIL'`**: instale o Pillow usando o Python da `.venv` e abra o app com esse mesmo interpretador.
- **Aviso “Instale o modo automático”**: o app não conseguiu importar o `rembg` ou uma de suas dependências. Rode o teste abaixo para ver o erro completo.
- **`No matching distribution found` para `onnxruntime`**: o modo automático depende de uma distribuição compatível com a versão do Python, o sistema e a arquitetura da máquina. Use uma versão compatível do Python e recrie a `.venv` com ela.

Teste do modo automático no **macOS/Linux**:

```bash
.venv/bin/python -c "from rembg import new_session, remove; print('rembg OK')"
```

No **Windows**:

```powershell
.\.venv\Scripts\python.exe -c "from rembg import new_session, remove; print('rembg OK')"
```

Esse teste verifica os imports; o download do modelo só acontece ao usar o modo automático.

## Estrutura do projeto

```text
.
├── main.py               # Ponto de entrada
├── requirements.txt      # Dependências
├── interface/            # Janela principal e abas
└── servicos/             # Conversão, remoção e utilitários de imagem
```