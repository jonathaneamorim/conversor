import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from servicos.conversao import converter_lote


class AbaConversao(ttk.Frame):
    titulo = "Conversão para WebP"

    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app
        self.arquivos = ()
        self.qualidade = tk.StringVar(master=self, value="85")

        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=(0, 8))

        self.btn_selecionar = ttk.Button(
            barra, text="Selecionar imagens", command=self.selecionar
        )
        self.btn_selecionar.pack(side="left")

        ttk.Label(barra, text="Qualidade (0–100):").pack(side="left", padx=(12, 4))
        ttk.Spinbox(
            barra, from_=0, to=100, width=4, textvariable=self.qualidade
        ).pack(side="left")

        self.btn_converter = ttk.Button(
            barra, text="Converter", command=self.iniciar
        )
        self.btn_converter.pack(side="right")

        ttk.Label(self, text="Arquivos selecionados").pack(anchor="w")
        self.lista = tk.Listbox(self, height=7, exportselection=False)
        self.lista.pack(fill="both", expand=True, pady=(4, 10))

        ttk.Label(self, text="Resultados").pack(anchor="w")
        self.resultados = tk.Listbox(self, height=7, exportselection=False)
        self.resultados.pack(fill="both", expand=True, pady=(4, 0))

    def atualizar_botoes(self):
        livre = not self.app.ocupado
        self.btn_selecionar.state(["!disabled"] if livre else ["disabled"])
        self.btn_converter.state(
            ["!disabled"] if livre and self.arquivos else ["disabled"]
        )

    def limpar(self):
        self.arquivos = ()
        self.lista.delete(0, tk.END)
        self.resultados.delete(0, tk.END)

    def selecionar(self):
        caminhos = filedialog.askopenfilenames(
            parent=self.app, title="Selecione imagens JPG ou PNG"
        )
        if not caminhos:
            return

        self.limpar()
        self.arquivos = tuple(map(Path, caminhos))
        for arquivo in self.arquivos:
            self.lista.insert(tk.END, arquivo.name)

        self.app.status.set(f"{len(self.arquivos)} arquivo(s) selecionado(s).")
        self.atualizar_botoes()

    def iniciar(self):
        try:
            qualidade = int(self.qualidade.get())
            if not 0 <= qualidade <= 100:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Qualidade inválida", "Use um inteiro de 0 a 100.", parent=self.app
            )
            return

        pasta = filedialog.askdirectory(parent=self.app, title="Onde salvar os WebPs?")
        if pasta:
            self.resultados.delete(0, tk.END)
            self.app.executar(
                self, "Convertendo imagens…",
                converter_lote, self.arquivos, Path(pasta), qualidade,
            )

    def exibir_resultado(self, linhas, mesma_selecao):
        erros = sum(linha.startswith("Erro em ") for linha in linhas)
        self.app.status.set(
            f"Conversão concluída: {len(linhas) - erros} salvo(s), {erros} erro(s)."
        )
        if mesma_selecao:
            for linha in linhas:
                self.resultados.insert(tk.END, linha)