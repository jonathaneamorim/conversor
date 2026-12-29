import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from servicos.imagens import FORMATOS, abrir_imagem
from servicos.remocao import Removedor


class AbaRemocao(ttk.Frame):
    titulo = "Remoção de fundo"
    MARGEM = 8

    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app
        self.removedor = Removedor()
        self.arquivo = None
        self.areas = []
        self.foto = None
        self.mapa = None
        self.inicio = None
        self.rascunho = None
        self.modo = tk.StringVar(master=self, value="auto")

        barra = ttk.Frame(self)
        barra.pack(fill="x")
        self.btn_abrir = ttk.Button(barra, text="Abrir imagem", command=self.abrir)
        self.btn_abrir.pack(side="left")
        self.btn_limpar = ttk.Button(
            barra, text="Limpar áreas", command=self.limpar_areas
        )
        self.btn_limpar.pack(side="left", padx=6)
        self.btn_salvar = ttk.Button(
            barra, text="Remover e salvar", command=self.iniciar
        )
        self.btn_salvar.pack(side="right")

        opcoes = ttk.Frame(self)
        opcoes.pack(fill="x", pady=8)
        for rotulo, valor in (("Automático", "auto"), ("Manual", "manual")):
            ttk.Radiobutton(
                opcoes, text=rotulo, value=valor, variable=self.modo
            ).pack(side="left", padx=(0, 10))

        self.nome = ttk.Label(self, text="Nenhuma imagem aberta")
        self.nome.pack(anchor="w")
        ttk.Label(
            self, text="Arraste sobre a imagem para marcar áreas."
        ).pack(anchor="w", pady=(0, 6))

        self.canvas = tk.Canvas(self, bg="#292929", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<ButtonPress-1>", self.iniciar_area)
        self.canvas.bind("<B1-Motion>", self.arrastar_area)
        self.canvas.bind("<ButtonRelease-1>", self.terminar_area)

    def atualizar_botoes(self):
        livre = not self.app.ocupado
        for botao, ativo in (
            (self.btn_abrir, livre),
            (self.btn_limpar, livre and bool(self.areas)),
            (self.btn_salvar, livre and self.arquivo is not None),
        ):
            botao.state(["!disabled"] if ativo else ["disabled"])

    def limpar(self):
        self.limpar_areas()
        self.canvas.delete("all")
        self.arquivo = self.foto = self.mapa = None
        self.nome.config(text="Nenhuma imagem aberta")
        self.atualizar_botoes()

    def abrir(self):
        caminho = filedialog.askopenfilename(
            parent=self.app, title="Abra uma imagem JPG, PNG ou WebP"
        )
        if not caminho:
            return

        arquivo = Path(caminho)
        try:
            imagem, formato = abrir_imagem(arquivo, FORMATOS)
            with imagem:
                if arquivo.suffix.lower() not in FORMATOS[formato]:
                    raise ValueError(f"A extensão não corresponde ao formato {formato}.")
                largura, altura = imagem.size
                self.update_idletasks()
                margem_total = 2 * self.MARGEM
                imagem.thumbnail((
                    max(1, self.canvas.winfo_width() - margem_total),
                    max(1, self.canvas.winfo_height() - margem_total),
                ))
                pw, ph = imagem.size
                foto = ImageTk.PhotoImage(imagem, master=self)
        except (OSError, ValueError, Image.DecompressionBombError) as erro:
            messagebox.showerror(
                "Não foi possível abrir a imagem", str(erro), parent=self.app
            )
            return

        self.limpar()
        self.arquivo, self.foto = arquivo, foto
        self.mapa = (pw, ph, largura, altura)
        self.canvas.create_image(
            self.MARGEM, self.MARGEM, anchor="nw", image=self.foto
        )
        self.nome.config(text=arquivo.name)
        self.app.status.set("Imagem aberta.")
        self.atualizar_botoes()

    def limitar_ponto(self, evento):
        pw, ph, _, _ = self.mapa
        m = self.MARGEM
        return (
            min(max(evento.x, m), m + pw),
            min(max(evento.y, m), m + ph),
        )

    def iniciar_area(self, evento):
        if self.app.ocupado or self.mapa is None:
            return

        pw, ph, _, _ = self.mapa
        m = self.MARGEM
        if not (m <= evento.x < m + pw and m <= evento.y < m + ph):
            return

        self.inicio = (evento.x, evento.y)
        self.rascunho = self.canvas.create_rectangle(
            *self.inicio, *self.inicio, outline="#00e5ff", width=2, tags="area"
        )
        self.canvas.grab_set()

    def arrastar_area(self, evento):
        if self.inicio is not None:
            self.canvas.coords(self.rascunho, *self.inicio, *self.limitar_ponto(evento))

    def terminar_area(self, evento):
        if self.inicio is None:
            return

        self.canvas.grab_release()
        fim = self.limitar_ponto(evento)
        x0, x1 = sorted((self.inicio[0], fim[0]))
        y0, y1 = sorted((self.inicio[1], fim[1]))
        pw, ph, largura, altura = self.mapa
        m = self.MARGEM

        if x1 - x0 < 2 or y1 - y0 < 2:
            self.canvas.delete(self.rascunho)
        else:
            self.canvas.coords(self.rascunho, x0, y0, x1, y1)
            self.areas.append((
                (x0 - m) * largura // pw,
                (y0 - m) * altura // ph,
                ((x1 - m) * largura + pw - 1) // pw,
                ((y1 - m) * altura + ph - 1) // ph,
            ))

        self.inicio = self.rascunho = None
        self.atualizar_botoes()

    def limpar_areas(self):
        if self.inicio is not None:
            self.canvas.grab_release()
        self.inicio = self.rascunho = None
        self.areas.clear()
        self.canvas.delete("area")
        self.atualizar_botoes()

    def iniciar(self):
        modo = self.modo.get()
        if modo == "manual" and not self.areas:
            messagebox.showinfo(
                "Marque uma área", "Arraste sobre a área que deseja apagar.",
                parent=self.app,
            )
            return

        pasta = filedialog.askdirectory(parent=self.app, title="Onde salvar a imagem?")
        if not pasta:
            return

        mensagem = "Removendo fundo…"
        if modo == "auto" and self.removedor.sessao is None:
            mensagem = "Preparando o modelo. O primeiro uso pode demorar."

        self.app.executar(
            self, mensagem, self.removedor.salvar,
            self.arquivo, Path(pasta), tuple(self.areas), modo,
        )

    def exibir_resultado(self, caminho, mesma_selecao):
        aviso = ""
        if caminho.suffix.lower() in {".jpg", ".jpeg"}:
            aviso = " As áreas removidas ficaram brancas."
        self.app.status.set(f"Salvo em: {caminho}{aviso}")