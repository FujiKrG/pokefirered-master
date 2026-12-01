import sys
from pathlib import Path

from PIL import Image


SIZE = (240, 160)
TILE_SIZE = 8
TILE_COLUMNS = SIZE[0] // TILE_SIZE
TILE_ROWS = SIZE[1] // TILE_SIZE


def build_background_tiles(source_path: str) -> bytes:
    image = Image.open(source_path)
    if image.mode != "P":
        raise ValueError(f"Expected an indexed PNG, got {image.mode}")
    if image.size != SIZE:
        raise ValueError(f"Expected {SIZE} background, got {image.size}")

    pixels = image.load()
    tiles = bytearray()

    for tile_y in range(TILE_ROWS):
        for tile_x in range(TILE_COLUMNS):
            for y in range(TILE_SIZE):
                for x in range(TILE_SIZE):
                    tiles.append(pixels[tile_x * TILE_SIZE + x, tile_y * TILE_SIZE + y])

    return bytes(tiles)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: convert_intro_xy_background.py input.png output.8bpp")

    output = Path(sys.argv[2])
    if output.suffix != ".8bpp":
        raise ValueError(f"Unsupported output type: {output.suffix}")
    output.write_bytes(build_background_tiles(sys.argv[1]))