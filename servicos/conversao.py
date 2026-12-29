from PIL import Image

from .imagens import abrir_imagem, caminho_livre


def converter_lote(arquivos, pasta, qualidade):
    """Converte JPG e PNG para WebP e retorna um resultado por arquivo."""
    resultados = []

    for arquivo in arquivos:
        try:
            imagem, _ = abrir_imagem(arquivo, {"JPEG", "PNG"})
            with imagem:
                destino = caminho_livre(pasta, arquivo.stem, ".webp")
                imagem.save(destino, format="WEBP", quality=qualidade)

            resultados.append(f"{arquivo.name} → {destino.name}")
        except (OSError, ValueError, Image.DecompressionBombError) as erro:
            resultados.append(f"Erro em {arquivo.name}: {erro}")

    return resultados