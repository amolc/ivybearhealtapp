#!/usr/bin/env python3
"""
Automatically split a composite grid image into tiles by detecting low-variance gutters.

Usage:
  python3 scripts/split_image_grid_auto.py <input_image_path> <output_dir> [prefix]

- Detects vertical and horizontal separators (gutters) using per-column/row standard deviation.
- Creates crops from the intersections of detected content regions.
- Adds a small padding to each crop to avoid cutting essential edges.
"""
import sys
import os
from typing import List, Tuple
from PIL import Image
import numpy as np


def _groups_from_mask(mask: np.ndarray) -> List[Tuple[int, int]]:
    """Return list of (start, end) indices for contiguous True runs in a boolean mask."""
    groups = []
    in_group = False
    start = 0
    for i, val in enumerate(mask):
        if val and not in_group:
            in_group = True
            start = i
        elif not val and in_group:
            in_group = False
            groups.append((start, i - 1))
    if in_group:
        groups.append((start, len(mask) - 1))
    return groups


def main():
    if len(sys.argv) < 3:
        print("Usage: python3 scripts/split_image_grid_auto.py <input_image_path> <output_dir> [prefix]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_dir = sys.argv[2]
    prefix = sys.argv[3] if len(sys.argv) >= 4 else os.path.splitext(os.path.basename(input_path))[0]

    if not os.path.isfile(input_path):
        print(f"Error: input file not found: {input_path}")
        sys.exit(1)

    os.makedirs(output_dir, exist_ok=True)

    img = Image.open(input_path)
    gray = img.convert("L")
    arr = np.array(gray)
    h, w = arr.shape

    # Compute per-column/row standard deviations
    col_std = arr.std(axis=0)
    row_std = arr.std(axis=1)

    # Thresholds based on distribution percentiles
    col_thr = np.percentile(col_std, 15)  # columns with std below are likely gutters
    row_thr = np.percentile(row_std, 15)  # rows with std below are likely gutters

    # Build masks of content (True where not gutter)
    col_content = col_std > col_thr
    row_content = row_std > row_thr

    # Merge tiny gaps/noise with simple morphological closing
    def close_mask(mask, window=3):
        out = mask.copy()
        for i in range(len(mask)):
            left = max(0, i - window)
            right = min(len(mask), i + window + 1)
            # If majority in window is True, set center True
            if out[i] is False and mask[left:right].mean() > 0.5:
                out[i] = True
        return out

    col_content = close_mask(col_content, 2)
    row_content = close_mask(row_content, 2)

    col_groups = _groups_from_mask(col_content)
    row_groups = _groups_from_mask(row_content)

    if len(col_groups) * len(row_groups) < 1:
        print("Detection failed: no content groups found.")
        print(f"Column groups: {col_groups}\nRow groups: {row_groups}")
        sys.exit(2)

    # Sort groups by position
    col_groups.sort(key=lambda g: g[0])
    row_groups.sort(key=lambda g: g[0])

    # Pad crops slightly within bounds
    pad_x = max(2, w // 400)  # ~0.25% width
    pad_y = max(2, h // 400)  # ~0.25% height

    index = 1
    for rstart, rend in row_groups:
        for cstart, cend in col_groups:
            left = max(0, cstart - pad_x)
            right = min(w, cend + pad_x + 1)
            upper = max(0, rstart - pad_y)
            lower = min(h, rend + pad_y + 1)
            tile = img.crop((left, upper, right, lower))
            out_path = os.path.join(output_dir, f"{prefix}_auto_screen_{index}.png")
            tile.save(out_path, format="PNG")
            print(f"Saved: {out_path}  (box: {left},{upper},{right},{lower})")
            index += 1

    print(f"Done. Generated {index - 1} screens.")


if __name__ == "__main__":
    main()