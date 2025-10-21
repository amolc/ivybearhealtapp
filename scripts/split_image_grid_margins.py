#!/usr/bin/env python3
"""
Split a composite image arranged as <cols>×<rows>, with fixed inner margins
cropped from each cell.

Usage:
  python3 scripts/split_image_grid_margins.py <input> <out_dir> <cols> <rows> <margin_x> <margin_y> [prefix]

Notes:
- margin_x/margin_y are pixels trimmed from left/right and top/bottom of each cell.
- The last column/row absorb remainder pixels.
"""
import sys
import os
from PIL import Image


def main():
    if len(sys.argv) < 7:
        print("Usage: python3 scripts/split_image_grid_margins.py <input> <out_dir> <cols> <rows> <margin_x> <margin_y> [prefix]")
        sys.exit(1)

    input_path = sys.argv[1]
    out_dir = sys.argv[2]
    cols = int(sys.argv[3])
    rows = int(sys.argv[4])
    mx = int(sys.argv[5])
    my = int(sys.argv[6])
    prefix = sys.argv[7] if len(sys.argv) >= 8 else os.path.splitext(os.path.basename(input_path))[0]

    if not os.path.isfile(input_path):
        print(f"Error: input file not found: {input_path}")
        sys.exit(1)

    os.makedirs(out_dir, exist_ok=True)

    img = Image.open(input_path)
    W, H = img.size
    cw = W // cols
    ch = H // rows

    index = 1
    for r in range(rows):
        for c in range(cols):
            left = c * cw
            top = r * ch
            right = (c + 1) * cw if c < cols - 1 else W
            bottom = (r + 1) * ch if r < rows - 1 else H

            # apply inner margins
            left2 = max(left + mx, left)
            right2 = max(left2 + 1, right - mx)
            top2 = max(top + my, top)
            bottom2 = max(top2 + 1, bottom - my)

            tile = img.crop((left2, top2, right2, bottom2))
            out_path = os.path.join(out_dir, f"{prefix}_margins_{index}.png")
            tile.save(out_path, format="PNG")
            print(f"Saved: {out_path} (box {left2},{top2},{right2},{bottom2}))")
            index += 1

    print(f"Done. Generated {index - 1} tiles with margins.")


if __name__ == "__main__":
    main()