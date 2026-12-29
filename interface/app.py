import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from tkinter import messagebox, ttk

from .conversao import AbaConversao
from .remocao import AbaRemocao


class Aplicacao(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Ferramentas de imagem")
        self.geometry("780x600")
        self.minsize(620, 500)

        self.executor = ThreadPoolExecutor(max_workers=1)
        self.trabalho = None
        self.geracao = 0
        self.status = tk.StringVar(value="Pronto")

        self.abas = ttk.Notebook(self)
        self.abas.pack(fill="both", expand=True, padx=12, pady=12)

        self.componentes = [
            AbaConversao(self.abas, self),
            AbaRemocao(self.abas, self),
        ]
        for aba in self.componentes:
            self.abas.add(aba, text=aba.titulo)

        ttk.Label(self, textvariable=self.status, wraplength=590).pack(
            anchor="w", padx=12, pady=(0, 10)
        )

        self.aba_atual = self.abas.select()
        self.abas.bind("<<NotebookTabChanged>>", self.trocar_aba)
        self.protocol("WM_DELETE_WINDOW", self.fechar)
        self.atualizar_botoes()

    @property
    def ocupado(self):
        return self.trabalho is not None

    def atualizar_botoes(self):
        for aba in self.componentes:
            aba.atualizar_botoes()

    def trocar_aba(self, evento=None):
        atual = self.abas.select()
        if atual == self.aba_atual:
            return

        self.aba_atual = atual
        self.geracao += 1
        for aba in self.componentes:
            aba.limpar()

        if not self.ocupado:
            self.status.set("Pronto")
        self.atualizar_botoes()

    def executar(self, aba, mensagem, funcao, *args):
        if self.ocupado:
            return

        self.status.set(mensagem)
        self.trabalho = self.executor.submit(funcao, *args)
        self.atualizar_botoes()
        self.after(100, self.verificar_trabalho, aba, self.geracao)

    def verificar_trabalho(self, aba, geracao):
        if not self.trabalho.done():
            self.after(100, self.verificar_trabalho, aba, geracao)
            return

        concluido, self.trabalho = self.trabalho, None
        self.atualizar_botoes()
        try:
            resultado = concluido.result()
        except Exception as erro:
            self.status.set("Não foi possível concluir a operação.")
            messagebox.showerror("Erro", str(erro), parent=self)
            return

        # O trabalho termina mesmo se o usuário trocar de aba,
        # mas não repõe resultados na lista que foi limpa.
        aba.exibir_resultado(resultado, geracao == self.geracao)

    def fechar(self):
        if self.ocupado:
            messagebox.showinfo(
                "Processamento em andamento",
                "Aguarde a operação terminar.",
                parent=self,
            )
            return
        self.executor.shutdown(wait=False)
        self.destroy()