import sys
from pathlib import Path

from PIL import Image


FRAME_COUNT = 24
FRAME_SIZE = (240, 160)


def main(source_path: str, output_path: str) -> None:
    image = Image.open(source_path).convert("RGB")
    expected_size = (FRAME_SIZE[0] * FRAME_COUNT, FRAME_SIZE[1])
    if image.size != expected_size:
        raise ValueError(f"Expected {expected_size} explosion sheet, got {image.size}")

    pixels = list(image.get_flattened_data())
    key_color = pixels[0]
    if any(image.getpixel(point) != key_color for point in (
        (0, 0), (image.width - 1, 0),
        (0, image.height - 1), (image.width - 1, image.height - 1),
    )):
        raise ValueError("Explosion sheet corners must share the background color")

    colors = [key_color]
    colors.extend(sorted(set(pixels) - {key_color}))
    if len(colors) > 16:
        raise ValueError(f"4bpp explosion supports at most 16 colors, got {len(colors)}")

    color_indices = {color: index for index, color in enumerate(colors)}
    indexed = Image.frombytes(
        "P",
        image.size,
        bytes(color_indices[color] for color in pixels),
    )
    palette = [component for color in colors for component in color]
    palette.extend([0] * (768 - len(palette)))
    indexed.putpalette(palette)
    indexed.save(output_path)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: convert_intro_xy_explosion.py input.png output.png")
    main(sys.argv[1], sys.argv[2])
