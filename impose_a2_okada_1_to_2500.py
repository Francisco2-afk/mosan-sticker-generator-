#!/usr/bin/env python3
"""
A2 Sticker Imposition & Sequential Numbering Script (1 to 2500)
- Sticker size: 3.548 in (W) x 2.948 in (H)
- Sheet size: A2 Landscape (23.39 in x 16.54 in)
- Grid: 6 columns x 5 rows = 30 stickers per sheet (84 sheets total for 2,500)
- Covers existing "0312" inside the yellow peel-sticker circle and writes 0001..2500
"""

import os
import math
import fitz  # PyMuPDF: pip install pymupdf

# --- CONFIGURATION ---
INPUT_PDF = "your_sticker.pdf"      # Rename or set path to your uploaded PDF
OUTPUT_DIR = "output_a2_batches"
START_NUM = 1
END_NUM = 2500
ZERO_PAD = 4                        # 4 digits: 0001 to 2500
BATCH_PAGES = 42                    # Split into 2 files of 42 A2 pages each (no timeout/memory issues)

# Dimensions in points (1 inch = 72 points)
INCH = 72.0
STICKER_W = 3.548 * INCH
STICKER_H = 2.948 * INCH

# A2 Landscape (23.39 in x 16.54 in)
A2_W = 23.39 * INCH
A2_H = 16.54 * INCH
COLS = 6
ROWS = 5
PER_SHEET = COLS * ROWS             # 30 stickers per A2 sheet

# Center the 6x5 block on the A2 sheet (set GAP_X / GAP_Y > 0 if you want spacing)
GAP_X = 0.0 * INCH
GAP_Y = 0.0 * INCH
BLOCK_W = COLS * STICKER_W + (COLS - 1) * GAP_X
BLOCK_H = ROWS * STICKER_H + (ROWS - 1) * GAP_Y
MARGIN_X = (A2_W - BLOCK_W) / 2.0
MARGIN_Y = (A2_H - BLOCK_H) / 2.0

# Yellow circle coordinates (normalized 0..1 relative to sticker width & height)
# Adjusted for the yellow peel-sticker circle on the right side of the OKADA design
CIRCLE_CENTER_X_RATIO = 0.725
CIRCLE_CENTER_Y_RATIO = 0.505
MASK_RADIUS_RATIO = 0.072
YELLOW_FILL_RGB = (1.0, 0.949, 0.0)   # #FFF200 bright yellow match
TEXT_COLOR_RGB = (0.08, 0.08, 0.08)   # Dark charcoal/black ink


def build_single_numbered_sticker(src_doc, number_str):
    """Creates a temporary 1-page PDF of the sticker with the updated number."""
    temp_doc = fitz.open()
    page = temp_doc.new_page(width=STICKER_W, height=STICKER_H)
    page.show_pdf_page(page.rect, src_doc, 0)

    # 1. Mask out the existing '0312' text inside the yellow circle
    cx = STICKER_W * CIRCLE_CENTER_X_RATIO
    cy = STICKER_H * CIRCLE_CENTER_Y_RATIO
    r = STICKER_W * MASK_RADIUS_RATIO
    mask_rect = fitz.Rect(cx - r * 1.15, cy - r * 0.75, cx + r * 1.15, cy + r * 0.75)
    page.draw_rect(mask_rect, color=YELLOW_FILL_RGB, fill=YELLOW_FILL_RGB)

    # 2. Insert the new sequential number centered in the yellow circle
    text_box = fitz.Rect(cx - r * 1.4, cy - r * 0.85, cx + r * 1.4, cy + r * 0.85)
    font_size = STICKER_H * 0.095
    page.insert_textbox(
        text_box,
        number_str,
        fontsize=font_size,
        fontname="hebo",  # Helvetica Bold
        color=TEXT_COLOR_RGB,
        align=fitz.TEXT_ALIGN_CENTER,
    )
    return temp_doc


def generate_a2_sheets():
    if not os.path.exists(INPUT_PDF):
        raise FileNotFoundError(f"Could not find '{INPUT_PDF}'. Place your PDF in this folder.")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    src_doc = fitz.open(INPUT_PDF)

    total_items = END_NUM - START_NUM + 1
    total_sheets = math.ceil(total_items / PER_SHEET)
    total_batches = math.ceil(total_sheets / BATCH_PAGES)

    print(f"Generating {total_items} stickers across {total_sheets} A2 sheets ({total_batches} PDF files)...")

    current_num = START_NUM
    for batch_idx in range(total_batches):
        out_doc = fitz.open()
        sheets_in_batch = min(BATCH_PAGES, total_sheets - batch_idx * BATCH_PAGES)
        batch_start_num = current_num

        for _ in range(sheets_in_batch):
            if current_num > END_NUM:
                break
            a2_page = out_doc.new_page(width=A2_W, height=A2_H)

            for row in range(ROWS):
                for col in range(COLS):
                    if current_num > END_NUM:
                        break
                    num_str = str(current_num).zfill(ZERO_PAD)
                    x0 = MARGIN_X + col * (STICKER_W + GAP_X)
                    y0 = MARGIN_Y + row * (STICKER_H + GAP_Y)
                    slot_rect = fitz.Rect(x0, y0, x0 + STICKER_W, y0 + STICKER_H)

                    sticker_doc = build_single_numbered_sticker(src_doc, num_str)
                    a2_page.show_pdf_page(slot_rect, sticker_doc, 0)
                    sticker_doc.close()

                    current_num += 1

        batch_end_num = current_num - 1
        out_path = os.path.join(
            OUTPUT_DIR,
            f"OKADA_A2_30up_{str(batch_start_num).zfill(ZERO_PAD)}_to_{str(batch_end_num).zfill(ZERO_PAD)}.pdf"
        )
        out_doc.save(out_path, garbage=4, deflate=True)
        out_doc.close()
        print(f"Saved: {out_path}")

    src_doc.close()
    print("Done!")


if __name__ == "__main__":
    generate_a2_sheets()