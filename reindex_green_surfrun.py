
from pathlib import Path
from PIL import Image

BASE = Path("graphics/object_events/pics/people")
OUTPUT = BASE / "reindexed"

OUTPUT.mkdir(exist_ok=True)

FILES = [
    {
        "source": "green_roller_skates_a.png",
        "reference": "green_normal_a.png",
        "mapping": {**{i: i + 1 for i in range(13)}, 13: 0},
        "source_transparency": 13,
    },
    {
        "source": "green_roller_skates_b.png",
        "reference": "green_normal_b.png",
        "mapping": {0: 1, 1: 2, 2: 3, 3: 4, 4: 0},
        "source_transparency": 4,
    },
]

for config in FILES:
    source_path = BASE / config["source"]
    reference_path = BASE / config["reference"]

    source = Image.open(source_path)
    reference = Image.open(reference_path)

    if source.mode != "P" or reference.mode != "P":
        raise ValueError("As imagens precisam estar no modo P.")

    if source.height != reference.height:
        raise ValueError(f"Altura incompatível: {source_path.name}")

    if source.width % 32 != 0 or source.height != 32:
        raise ValueError(f"Dimensões inesperadas: {source_path.name}")

    source_palette = source.getpalette()
    reference_palette = reference.getpalette()

    mapping = config["mapping"]
    transparency = config["source_transparency"]

    # Verifica se as cores opacas correspondem à referência.
    used_indices = set(source.tobytes())

    for old_index in used_indices:
        if old_index == transparency:
            continue

        new_index = mapping.get(old_index, old_index)

        old_color = tuple(
            source_palette[old_index * 3:old_index * 3 + 3]
        )

        new_color = tuple(
            reference_palette[new_index * 3:new_index * 3 + 3]
        )

        if old_color != new_color:
            raise ValueError(
                f"Cor incompatível em {source_path.name}: "
                f"índice {old_index} -> {new_index}"
            )

    # Cria uma tabela de conversão dos índices.
    lut = list(range(256))

    for old_index, new_index in mapping.items():
        lut[old_index] = new_index

    # Reindexa os pixels sem alterar suas posições.
    fixed = source.point(lut)

    # Utiliza exatamente a paleta da imagem Normal.
    fixed.putpalette(reference_palette)
    fixed.info["transparency"] = 0

    output_path = OUTPUT / source_path.name
    fixed.save(output_path)

    print(f"Corrigido: {output_path}")
    print(f"Dimensões: {fixed.size}")
    print(f"Quadros: {fixed.width // 32}")
