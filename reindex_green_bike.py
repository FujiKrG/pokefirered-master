from pathlib import Path
from collections import defaultdict
from PIL import Image

BASE = Path("graphics/object_events/pics/people")
OUTPUT = BASE / "reindexed"

FILES = [
    {
        "source": "green_bike_a.png",
        "reference": "green_normal_a.png",
    },
    {
        "source": "green_bike_b.png",
        "reference": "green_normal_b.png",
    },
]


def get_transparency_index(image: Image.Image, filename: str) -> int:
    """Return the single fully-transparent palette index from a P-mode PNG."""
    transparency = image.info.get("transparency")

    if isinstance(transparency, int):
        return transparency

    # Pillow may expose a PNG tRNS palette as a sequence of alpha values.
    if isinstance(transparency, (bytes, bytearray, list, tuple)):
        transparent_indices = [
            index for index, alpha in enumerate(transparency) if alpha == 0
        ]
        if len(transparent_indices) == 1:
            return transparent_indices[0]
        if len(transparent_indices) > 1:
            raise ValueError(
                f"{filename}: encontrei mais de um índice totalmente transparente: "
                f"{transparent_indices}"
            )

    raise ValueError(
        f"{filename}: não consegui detectar o índice transparente no PNG. "
        "Confira se a imagem possui transparência de paleta (modo P)."
    )


def get_palette_color(palette: list[int], index: int, filename: str) -> tuple[int, int, int]:
    offset = index * 3
    if offset + 3 > len(palette):
        raise ValueError(f"{filename}: a paleta não possui o índice {index}.")
    return tuple(palette[offset:offset + 3])


def build_mapping(
    source: Image.Image,
    reference: Image.Image,
    source_name: str,
    reference_name: str,
) -> tuple[dict[int, int], int, int]:
    source_transparency = get_transparency_index(source, source_name)
    reference_transparency = get_transparency_index(reference, reference_name)

    source_palette = source.getpalette()
    reference_palette = reference.getpalette()
    if source_palette is None or reference_palette is None:
        raise ValueError(f"{source_name}: não foi possível ler a paleta da imagem.")

    # A imagem Normal já está reindexada: o índice 0 é transparente.
    # Use apenas os índices realmente presentes no sprite de referência para
    # ignorar entradas vazias/padding da paleta (que podem repetir preto).
    if reference_transparency != 0:
        raise ValueError(
            f"{reference_name}: esperava transparência no índice 0, "
            f"mas encontrei {reference_transparency}."
        )

    reference_colors: dict[tuple[int, int, int], list[int]] = defaultdict(list)
    reference_used_indices = set(reference.getdata()) - {reference_transparency}
    for new_index in sorted(reference_used_indices):
        color = get_palette_color(reference_palette, new_index, reference_name)
        reference_colors[color].append(new_index)

    mapping: dict[int, int] = {}
    used_indices = set(source.getdata())

    for old_index in sorted(used_indices):
        if old_index == source_transparency:
            mapping[old_index] = 0
            continue

        color = get_palette_color(source_palette, old_index, source_name)
        matches = reference_colors.get(color, [])

        if not matches:
            raise ValueError(
                f"{source_name}: a cor RGB {color} do índice {old_index} "
                f"não existe entre as cores usadas pela paleta de "
                f"{reference_name}. Nenhum arquivo foi salvo."
            )
        if len(matches) > 1:
            raise ValueError(
                f"{source_name}: a cor RGB {color} do índice {old_index} "
                f"é ambígua na paleta de {reference_name}; índices possíveis: "
                f"{matches}. Nenhum arquivo foi salvo."
            )

        mapping[old_index] = matches[0]

    return mapping, source_transparency, reference_transparency


def main() -> None:
    # Primeiro valida os dois sprites. Assim, uma falha no segundo não deixa
    # apenas metade dos arquivos reindexados na pasta de saída.
    prepared = []

    for config in FILES:
        source_path = BASE / config["source"]
        reference_path = BASE / config["reference"]

        if not source_path.is_file():
            raise FileNotFoundError(f"Sprite não encontrado: {source_path}")
        if not reference_path.is_file():
            raise FileNotFoundError(f"Imagem de referência não encontrada: {reference_path}")

        with Image.open(source_path) as source_file, Image.open(reference_path) as reference_file:
            source = source_file.copy()
            reference = reference_file.copy()

        if source.mode != "P" or reference.mode != "P":
            raise ValueError(
                f"{source_path.name}: source e referência precisam estar no modo P "
                f"(recebido: {source.mode} e {reference.mode})."
            )

        if source.size != reference.size:
            raise ValueError(
                f"Dimensões incompatíveis: {source_path.name} {source.size} / "
                f"{reference_path.name} {reference.size}."
            )

        if source.height != 32 or source.width % 32 != 0:
            raise ValueError(
                f"Dimensões inesperadas em {source_path.name}: {source.size}. "
                "Esperado: altura 32 e largura múltipla de 32."
            )

        mapping, source_transparency, reference_transparency = build_mapping(
            source, reference, source_path.name, reference_path.name
        )

        lut = list(range(256))
        for old_index, new_index in mapping.items():
            lut[old_index] = new_index

        reindexed = source.point(lut)
        reindexed.putpalette(reference.getpalette())
        reindexed.info["transparency"] = 0

        prepared.append(
            {
                "source_path": source_path,
                "image": reindexed,
                "mapping": mapping,
                "source_transparency": source_transparency,
                "reference_transparency": reference_transparency,
            }
        )

    OUTPUT.mkdir(parents=True, exist_ok=True)

    for item in prepared:
        output_path = OUTPUT / item["source_path"].name
        item["image"].save(output_path, transparency=0)

        print(f"Reindexado: {output_path}")
        print(f"  Transparência de origem: {item['source_transparency']} -> 0")
        print(f"  Transparência da referência: {item['reference_transparency']}")
        print(f"  Mapeamento usado: {dict(sorted(item['mapping'].items()))}")
        print(f"  Dimensões: {item['image'].size}")
        print(f"  Frames: {item['image'].width // 32}")

    print("\nReindexação de Green Bike concluída.")


if __name__ == "__main__":
    main()
