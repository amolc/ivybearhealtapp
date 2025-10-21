#!/usr/bin/env python3
"""
Split a composite image arranged as a grid into separate images.

Usage:
  python3 scripts/split_image_grid.py <input_image_path> <output_dir> <cols> <rows> [prefix]

Examples:
  # 4 screens in one row
  python3 scripts/split_image_grid.py assets/image1.jpeg outputs 4 1 image1

  # 8 screens in a 4x2 grid
  python3 scripts/split_image_grid.py assets/image2.jpeg outputs 4 2 image2

Notes:
- If the width/height are not perfectly divisible, the last column/row absorbs the remainder.
- Output files are named: <prefix>_screen_1.png … <prefix>_screen_N.png
"""
import sys
import os
from PIL import Image


def main():
    if len(sys.argv) < 5:
        print("Usage: python3 scripts/split_image_grid.py <input_image_path> <output_dir> <cols> <rows> [prefix]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_dir = sys.argv[2]
    try:
        cols = int(sys.argv[3])
        rows = int(sys.argv[4])
    except ValueError:
        print("Error: cols and rows must be integers")
        sys.exit(1)

    prefix = sys.argv[5] if len(sys.argv) >= 6 else os.path.splitext(os.path.basename(input_path))[0]

    if not os.path.isfile(input_path):
        print(f"Error: input file not found: {input_path}")
        sys.exit(1)

    os.makedirs(output_dir, exist_ok=True)

    img = Image.open(input_path)
    width, height = img.size

    cell_w = width // cols
    cell_h = height // rows

    index = 1
    for r in range(rows):
        for c in range(cols):
            left = c * cell_w
            upper = r * cell_h
            right = (c + 1) * cell_w if c < cols - 1 else width
            lower = (r + 1) * cell_h if r < rows - 1 else height
            box = (left, upper, right, lower)
            tile = img.crop(box)
            out_path = os.path.join(output_dir, f"{prefix}_screen_{index}.png")
            tile.save(out_path, format="PNG")
            print(f"Saved: {out_path}")
            index += 1

    print(f"Done. Generated {index - 1} screens in: {output_dir}")


if __name__ == "__main__":
    main()