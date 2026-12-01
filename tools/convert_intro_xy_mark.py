import sys
from pathlib import Path

from PIL import Image


SIZE = (88, 80)


def main(source_path: str, output_path: str) -> None:
    image = Image.open(source_path).convert("P")
    if image.size != SIZE:
        raise ValueError(f"Expected {SIZE} mark, got {image.size}")

    pixels = image.load()
    tiles = bytearray(64)
    for tile_y in range(0, SIZE[1], 8):
        for tile_x in range(0, SIZE[0], 8):
            for y in range(tile_y, tile_y + 8):
                for x in range(tile_x, tile_x + 8):
                    tiles.append(pixels[x, y])

    Path(output_path).write_bytes(tiles)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: convert_intro_xy_mark.py input.png output.8bpp")
    main(sys.argv[1], sys.argv[2])
