import struct
import sys
from pathlib import Path

from PIL import Image


SIZE = (240, 160)
TILE_COLUMNS = SIZE[0] // 8
TILE_ROWS = SIZE[1] // 8
BLANK_TILE = 176
TILE_BASE = 178
PALETTE_BANK = 15


def build_border(source_path: str):
    image = Image.open(source_path).convert("RGBA")
    if image.size != SIZE:
        raise ValueError(f"Expected {SIZE} border, got {image.size}")

    alpha = image.getchannel("A")
    opaque = bytes(0 if value < 128 else 1 for value in alpha.get_flattened_data())
    unique_tiles = []
    tile_indices = {}
    tilemap = [BLANK_TILE | (PALETTE_BANK << 12)] * (32 * 32)

    for tile_y in range(TILE_ROWS):
        for tile_x in range(TILE_COLUMNS):
            tile = bytes(
                opaque[y * SIZE[0] + x]
                for y in range(tile_y * 8, tile_y * 8 + 8)
                for x in range(tile_x * 8, tile_x * 8 + 8)
            )
            tile_index = tile_indices.get(tile)
            if tile_index is None:
                tile_index = TILE_BASE + len(unique_tiles)
                if tile_index >= 1024:
                    raise ValueError("Border mask uses too many unique tiles")
                tile_indices[tile] = tile_index
                unique_tiles.append(tile)
            tilemap[tile_y * 32 + tile_x] = tile_index | (PALETTE_BANK << 12)

    tiles = bytearray()
    for tile in unique_tiles:
        for pixel in range(0, 64, 2):
            tiles.append(tile[pixel] | (tile[pixel + 1] << 4))

    tilemap_data = b"".join(struct.pack("<H", entry) for entry in tilemap)
    return bytes(tiles), tilemap_data


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: convert_intro_xy_border.py input.png output.4bpp|output.bin")
    tile_data, tilemap_data = build_border(sys.argv[1])
    output = Path(sys.argv[2])
    output.write_bytes(tile_data if output.suffix == ".4bpp" else tilemap_data)
