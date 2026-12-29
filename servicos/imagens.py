from pathlib import Path

from PIL import Image, ImageOps


FORMATOS = {
    "JPEG": {".jpg", ".jpeg"},
    "PNG": {".png"},
    "WEBP": {".webp"},
}


def abrir_imagem(caminho, formatos):
    """Detecta o formato pelo conteúdo e retorna a imagem em RGBA."""
    with Image.open(caminho) as original:
        formato = original.format
        if formato not in formatos:
            raise ValueError(f"Formato não suportado: {formato}")

        with ImageOps.exif_transpose(original) as orientada:
            return orientada.convert("RGBA"), formato


def caminho_livre(pasta: Path, nome: str, extensao: str) -> Path:
    """Acrescenta um sufixo numérico se o nome já estiver em uso."""
    destino = pasta / f"{nome}{extensao}"
    numero = 1

    while destino.exists():
        destino = pasta / f"{nome}_{numero}{extensao}"
        numero += 1

    return destino