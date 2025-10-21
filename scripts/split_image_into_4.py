#!/usr/bin/env python3
"""
Split a wide composite image of 4 phone mockups into 4 separate images.

Usage:
  python3 scripts/split_image_into_4.py <input_image_path> <output_dir>

Example:
  python3 scripts/split_image_into_4.py assets/screens_composite.png outputs/

Notes:
- Assumes the composite contains 4 screens arranged horizontally.
- If width is not perfectly divisible by 4, the last slice will include the remainder.
"""
import sys
import os
from PIL import Image


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 scripts/split_image_into_4.py <input_image_path> <output_dir>")
        sys.exit(1)

    input_path = sys.argv[1]
    output_dir = sys.argv[2]

    if not os.path.isfile(input_path):
        print(f"Error: input file not found: {input_path}")
        sys.exit(1)

    os.makedirs(output_dir, exist_ok=True)

    img = Image.open(input_path)
    width, height = img.size

    # Compute slice widths
    base_slice_w = width // 4
    slices = []
    for i in range(4):
        left = i * base_slice_w
        right = (i + 1) * base_slice_w if i < 3 else width  # last slice gets remainder
        box = (left, 0, right, height)
        slices.append(img.crop(box))

    # Save outputs
    for i, slice_img in enumerate(slices, start=1):
        out_path = os.path.join(output_dir, f"screen_{i}.png")
        slice_img.save(out_path, format="PNG")
        print(f"Saved: {out_path}")

    print(f"Done. Generated {len(slices)} screens in: {output_dir}")


if __name__ == "__main__":
    main()