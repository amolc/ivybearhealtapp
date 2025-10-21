#!/usr/bin/env python3
"""
Split an image arranged in a grid (cols × rows), but refine each tile by
trimming internal gutters/background within each cell.

Usage:
  python3 scripts/split_image_grid_refined.py <input> <out_dir> <cols> <rows> [prefix]

Approach:
- First split the image into equal cells (cols × rows).
- Inside each cell, compute per-column and per-row standard deviations.
- Trim columns/rows with very low variance (likely uniform background) from
  the cell edges, leaving the main content (phone) centered.
"""
import sys
import os
from PIL import Image
import numpy as np


def trim_cell(cell_img: Image.Image, pad_x: int = 4, pad_y: int = 4) -> Image.Image:
    gray = cell_img.convert("L")
    arr = np.array(gray)
    h, w = arr.shape
    col_std = arr.std(axis=0)
    row_std = arr.std(axis=1)

    # Thresholds relative to distribution; keep only columns/rows above threshold
    col_thr = np.percentile(col_std, 35)
    row_thr = np.percentile(row_std, 35)

    # Find first/last columns above threshold
    valid_cols = np.where(col_std > col_thr)[0]
    valid_rows = np.where(row_std > row_thr)[0]

    if valid_cols.size == 0 or valid_rows.size == 0:
        return cell_img  # fallback

    left = max(0, int(valid_cols.min()) - pad_x)
    right = min(w, int(valid_cols.max()) + pad_x + 1)
    top = max(0, int(valid_rows.min()) - pad_y)
    bottom = min(h, int(valid_rows.max()) + pad_y + 1)

    return cell_img.crop((left, top, right, bottom))


def main():
    if len(sys.argv) < 5:
        print("Usage: python3 scripts/split_image_grid_refined.py <input> <out_dir> <cols> <rows> [prefix]")
        sys.exit(1)

    input_path = sys.argv[1]
    out_dir = sys.argv[2]
    cols = int(sys.argv[3])
    rows = int(sys.argv[4])
    prefix = sys.argv[5] if len(sys.argv) >= 6 else os.path.splitext(os.path.basename(input_path))[0]

    if not os.path.isfile(input_path):
        print(f"Error: input file not found: {input_path}")
        sys.exit(1)

    os.makedirs(out_dir, exist_ok=True)

    img = Image.open(input_path)
    W, H = img.size
    cell_w = W // cols
    cell_h = H // rows

    index = 1
    for r in range(rows):
        for c in range(cols):
            left = c * cell_w
            top = r * cell_h
            right = (c + 1) * cell_w if c < cols - 1 else W
            bottom = (r + 1) * cell_h if r < rows - 1 else H
            cell = img.crop((left, top, right, bottom))
            trimmed = trim_cell(cell, pad_x=max(2, W // 800), pad_y=max(2, H // 800))
            out_path = os.path.join(out_dir, f"{prefix}_refined_{index}.png")
            trimmed.save(out_path, format="PNG")
            print(f"Saved: {out_path}")
            index += 1

    print(f"Done. Generated {index - 1} refined tiles.")


if __name__ == "__main__":
    main()