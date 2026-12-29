from PIL import Image, ImageChops, ImageDraw, ImageOps

from .imagens import FORMATOS, abrir_imagem, caminho_livre


class Removedor:
    def __init__(self):
        self.sessao = None

    def salvar(self, arquivo, pasta, areas, modo):
        """Remove o fundo e salva uma cópia com a extensão original."""
        if modo not in {"auto", "manual"}:
            raise ValueError(f"Modo de remoção inválido: {modo}")
        if modo == "manual" and not areas:
            raise ValueError("Marque pelo menos uma área para apagar.")

        imagem, formato = abrir_imagem(arquivo, FORMATOS)
        with imagem:
            if arquivo.suffix.lower() not in FORMATOS[formato]:
                extensao = arquivo.suffix or "(ausente)"
                raise ValueError(
                    f"A extensão {extensao} não corresponde "
                    f"ao formato detectado ({formato})."
                )

            with Image.new("L", imagem.size, 0) as selecao:
                desenho = ImageDraw.Draw(selecao)
                for x0, y0, x1, y1 in areas:
                    desenho.rectangle((x0, y0, x1 - 1, y1 - 1), fill=255)

                if modo == "manual":
                    manter = ImageOps.invert(selecao)
                else:
                    manter = self._mascara_automatica(
                        imagem, selecao if areas else None
                    )

            # Combina o recorte com a transparência que já existia.
            with manter, imagem.getchannel("A") as alfa_original:
                with ImageChops.multiply(alfa_original, manter) as alfa_final:
                    imagem.putalpha(alfa_final)

            destino = caminho_livre(
                pasta, f"{arquivo.stem}_sem_fundo", arquivo.suffix
            )
            self._exportar(imagem, destino, formato)

        return destino

    def _mascara_automatica(self, imagem, selecao):
        # O conversor e o modo manual funcionam sem importar o rembg.
        try:
            from rembg import new_session, remove
        except ImportError as erro:
            raise RuntimeError(
                'Instale o modo automático com: python -m pip install "rembg[cpu]"'
            ) from erro

        if self.sessao is None:
            self.sessao = new_session("u2net")

        # Analisa a imagem inteira, mas só aplica o recorte nas áreas marcadas.
        with imagem.convert("RGB") as rgb:
            with remove(rgb, session=self.sessao, only_mask=True) as resultado:
                with resultado.convert("L") as mascara:
                    if selecao is None:
                        return mascara.copy()

                    with Image.new("L", imagem.size, 255) as preservar:
                        return Image.composite(mascara, preservar, selecao)

    @staticmethod
    def _exportar(imagem, destino, formato):
        if formato == "JPEG":
            # JPEG não suporta transparência: preenche o fundo com branco.
            with Image.new("RGB", imagem.size, "white") as fundo:
                with imagem.getchannel("A") as alfa:
                    fundo.paste(imagem, (0, 0), alfa)
                fundo.save(destino, format="JPEG", quality=95)
        elif formato == "WEBP":
            imagem.save(destino, format="WEBP", lossless=True)
        else:
            imagem.save(destino, format="PNG")