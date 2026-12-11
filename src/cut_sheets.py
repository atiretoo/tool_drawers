# Copyright (C) 2026 Andrew Tyre
#
# This file is part of tool_drawers.
#
# tool_drawers is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

"""
5'x5' Baltic Birch (1525 x 1525 mm) sheet-goods layout verification and
cutting-diagram generator for Option B of tool_drawers.
"""

import os
from typing import List, Tuple, Dict, Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

from drawers import (
    CARCASS_WIDTH,
    CARCASS_HEIGHT,
    CARCASS_DEPTH,
    STRETCHER_WIDTH,
    DUST_CAP_WIDTH,
    BAY_WIDTH,
    DRAWER_BOX_WIDTH,
    DRAWER_BOX_DEPTH,
    DRAWER_INT_WIDTH,
    REVEAL,
    compute_bay_layout,
)

SHEET_W = 1525.0
SHEET_H = 1525.0
KERF = 3.2  # 1/8" saw kerf

PartRect = Tuple[str, float, float, float, float, str]  # (label, x, y, w, h, category)


def build_sheets() -> List[Dict[str, Any]]:
    """
    Construct the 4 verified 5'x5' Baltic Birch sheet layouts for Option B
    (Carcass + Bay 1 drawers + 6 mm dust shell).
    """
    layout = compute_bay_layout()
    by_num = {item["drawer_num"]: item for item in layout}

    # --- Sheet 1: 18 mm Baltic Birch (Carcass) ---
    y3 = 2.0 * (CARCASS_HEIGHT + KERF)
    s1_parts: List[PartRect] = [
        ("Side L", 0.0, 0.0, CARCASS_DEPTH, CARCASS_HEIGHT, "carcass"),
        ("Center Div", CARCASS_DEPTH + KERF, 0.0, CARCASS_DEPTH, CARCASS_HEIGHT, "carcass"),
        ("Side R", 0.0, CARCASS_HEIGHT + KERF, CARCASS_DEPTH, CARCASS_HEIGHT, "carcass"),
        ("Right-Bay Floor", CARCASS_DEPTH + KERF, CARCASS_HEIGHT + KERF, CARCASS_DEPTH, BAY_WIDTH, "carcass"),
        ("B1 Top Front", 0.0, y3, BAY_WIDTH, STRETCHER_WIDTH, "stretcher"),
        ("B1 Top Rear", BAY_WIDTH + KERF, y3, BAY_WIDTH, STRETCHER_WIDTH, "stretcher"),
        ("B1 Bot Front", 0.0, y3 + STRETCHER_WIDTH + KERF, BAY_WIDTH, STRETCHER_WIDTH, "stretcher"),
        ("B1 Bot Rear", BAY_WIDTH + KERF, y3 + STRETCHER_WIDTH + KERF, BAY_WIDTH, STRETCHER_WIDTH, "stretcher"),
        ("B2 Top Front", 0.0, y3 + 2.0 * (STRETCHER_WIDTH + KERF), BAY_WIDTH, STRETCHER_WIDTH, "stretcher"),
        ("B2 Top Rear", BAY_WIDTH + KERF, y3 + 2.0 * (STRETCHER_WIDTH + KERF), BAY_WIDTH, STRETCHER_WIDTH, "stretcher"),
    ]

    # --- Sheet 2: 6 mm Baltic Birch (Dust Shell) ---
    s2_parts: List[PartRect] = [
        ("Back Panel (1-piece)", 0.0, 0.0, CARCASS_WIDTH, CARCASS_HEIGHT, "dust"),
        ("Bay 1 Top Dust Cap", 0.0, CARCASS_HEIGHT + KERF, DUST_CAP_WIDTH, CARCASS_DEPTH, "dust"),
        ("Bay 2 Top Dust Cap", DUST_CAP_WIDTH + KERF, CARCASS_HEIGHT + KERF, DUST_CAP_WIDTH, CARCASS_DEPTH, "dust"),
        ("Bay 1 Bot Dust Cap", 2.0 * (DUST_CAP_WIDTH + KERF), CARCASS_HEIGHT + KERF, DUST_CAP_WIDTH, CARCASS_DEPTH, "dust"),
    ]

    # --- Sheet 3: 12 mm Baltic Birch #1 (All 5 Bottoms + Deep/Mid Sides) ---
    bw = DRAWER_BOX_WIDTH
    bd = DRAWER_BOX_DEPTH
    fbw = DRAWER_INT_WIDTH
    ffw = BAY_WIDTH - REVEAL

    h5 = by_num[5]["inside_h"]
    h4 = by_num[4]["inside_h"]
    h3 = by_num[3]["inside_h"]
    h2 = by_num[2]["inside_h"]
    h1 = by_num[1]["inside_h"]

    s3_parts: List[PartRect] = [
        # Rip A (X = 0 .. 711.2)
        ("D5 Bottom", 0.0, 0.0, bd, bw, "bottom"),
        ("D4 Bottom", 0.0, bw + KERF, bd, bw, "bottom"),
        ("D3 Bottom", 0.0, 2.0 * (bw + KERF), bd, bw, "bottom"),
        ("D1 Side L", 0.0, 3.0 * (bw + KERF), bd, h1, "side"),
        # Rip B (X = 714.4 .. 1425.6)
        ("D2 Bottom", bd + KERF, 0.0, bd, bw, "bottom"),
        ("D1 Bottom", bd + KERF, bw + KERF, bd, bw, "bottom"),
        ("D5 Side L", bd + KERF, 2.0 * (bw + KERF), bd, h5, "side"),
        ("D5 Side R", bd + KERF, 2.0 * (bw + KERF) + h5 + KERF, bd, h5, "side"),
        ("D4 Side L", bd + KERF, 2.0 * (bw + KERF) + 2.0 * (h5 + KERF), bd, h4, "side"),
        ("D4 Side R", bd + KERF, 2.0 * (bw + KERF) + 2.0 * (h5 + KERF) + h4 + KERF, bd, h4, "side"),
        # Rip C (X = 1428.8 .. 1525.0)
        ("D3 Side L", 2.0 * (bd + KERF), 0.0, h3, bd, "side"),
        ("D3 Side R", 2.0 * (bd + KERF), bd + KERF, h3, bd, "side"),
    ]

    # --- Sheet 4: 12 mm Baltic Birch #2 (False Fronts + F/B + Shallow Sides + Bay 2 Reserve) ---
    s4_parts: List[PartRect] = []
    y = 0.0
    for dnum in (5, 4, 3, 2, 1):
        fh = by_num[dnum]["ff_h"]
        s4_parts.append((f"D{dnum} False Front", 0.0, y, ffw, fh, "front"))
        y += fh + KERF
    for dnum in (5, 4, 3, 2):
        wh = by_num[dnum]["inside_h"]
        s4_parts.append((f"D{dnum} Front", 0.0, y, fbw, wh, "fb"))
        y += wh + KERF
        s4_parts.append((f"D{dnum} Back", 0.0, y, fbw, wh, "fb"))
        y += wh + KERF

    x2 = ffw + KERF
    y2 = 0.0
    for label, w, h, cat in (
        ("D2 Side L", bd, h2, "side"),
        ("D2 Side R", bd, h2, "side"),
        ("D1 Side R", bd, h1, "side"),
        ("D1 Front", fbw, h1, "fb"),
        ("D1 Back", fbw, h1, "fb"),
    ):
        s4_parts.append((label, x2, y2, w, h, cat))
        y2 += h + KERF

    return [
        {
            "title": "Sheet 1: 18 mm (3/4\") — Carcass Frame",
            "parts": s1_parts,
            "reserve": None,
        },
        {
            "title": "Sheet 2: 6 mm (1/4\") — Dust Shell & Back",
            "parts": s2_parts,
            "reserve": None,
        },
        {
            "title": "Sheet 3: 12 mm (1/2\") #1 — Bottoms & Deep Sides",
            "parts": s3_parts,
            "reserve": None,
        },
        {
            "title": "Sheet 4: 12 mm (1/2\") #2 — False Fronts, F/B & Shallow Sides",
            "parts": s4_parts,
            "reserve": (x2, y2, SHEET_W - x2, SHEET_H - y2, f"Bay 2 Reserve\n{SHEET_W - x2:.0f} x {SHEET_H - y2:.0f} mm\n({(SHEET_W - x2)*(SHEET_H - y2)/1e6:.2f} m²)"),
        },
    ]


def validate_sheet(title: str, parts: List[PartRect]) -> float:
    """
    Assert that all parts stay inside [0, SHEET_W] x [0, SHEET_H] and maintain
    at least KERF separation on X or Y between every pair of parts.
    Returns utilization percentage.
    """
    for i, (n1, x1, y1, w1, h1, _) in enumerate(parts):
        assert x1 >= -1e-6 and y1 >= -1e-6, f"{title}: {n1} has negative coordinate ({x1}, {y1})"
        assert x1 + w1 <= SHEET_W + 1e-6 and y1 + h1 <= SHEET_H + 1e-6, (
            f"{title}: {n1} exceeds 1525x1525 sheet ({x1 + w1:.1f}, {y1 + h1:.1f})"
        )
        for j in range(i + 1, len(parts)):
            n2, x2, y2, w2, h2, _ = parts[j]
            sep_x = (x1 + w1 + KERF <= x2 + 1e-6) or (x2 + w2 + KERF <= x1 + 1e-6)
            sep_y = (y1 + h1 + KERF <= y2 + 1e-6) or (y2 + h2 + KERF <= y1 + 1e-6)
            assert sep_x or sep_y, f"{title}: Kerf/overlap violation between {n1} and {n2}"

    used_area = sum(w * h for _, _, _, w, h, _ in parts)
    return 100.0 * used_area / (SHEET_W * SHEET_H)


def render_cut_diagrams(output_path: str) -> None:
    """Validate all 4 sheets and render a 2x2 cutting diagram PNG."""
    sheets = build_sheets()

    palette = {
        "carcass": "#E3C598",
        "stretcher": "#D4A373",
        "dust": "#C9B08C",
        "bottom": "#E8D5B7",
        "side": "#F2DFC2",
        "fb": "#FCECD2",
        "front": "#DFB887",
    }

    fig, axes = plt.subplots(2, 2, figsize=(15, 15), dpi=150)
    fig.patch.set_facecolor("white")

    for ax, sheet in zip(axes.flat, sheets):
        util = validate_sheet(sheet["title"], sheet["parts"])
        print(f"VALID {sheet['title']}: {len(sheet['parts'])} parts, {util:.1f}% used")

        ax.set_xlim(0, SHEET_W)
        ax.set_ylim(0, SHEET_H)
        ax.set_aspect("equal")
        ax.set_facecolor("#F4F4F4")
        ax.set_title(f"{sheet['title']} ({util:.1f}% used)", fontsize=11, fontweight="bold", pad=8)
        ax.set_xlabel("X (mm)", fontsize=8)
        ax.set_ylabel("Y (mm)", fontsize=8)
        ax.tick_params(labelsize=7)

        if sheet["reserve"] is not None:
            rx, ry, rw, rh, rlabel = sheet["reserve"]
            res_rect = patches.Rectangle(
                (rx, ry), rw, rh,
                linewidth=1.2, linestyle="--", edgecolor="#2E7D32", facecolor="#E8F5E9", alpha=0.8
            )
            ax.add_patch(res_rect)
            ax.text(
                rx + rw / 2, ry + rh / 2, rlabel,
                ha="center", va="center", fontsize=9, fontweight="bold", color="#1B5E20"
            )

        for label, x, y, w, h, cat in sheet["parts"]:
            rect = patches.Rectangle(
                (x, y), w, h,
                linewidth=0.9, edgecolor="#222222", facecolor=palette.get(cat, "#E6D5B8")
            )
            ax.add_patch(rect)

            dim_text = f"{w:.0f}×{h:.0f}"
            if min(w, h) >= 120:
                txt = f"{label}\n{dim_text}"
                fsize = 7.5 if min(w, h) > 250 else 6.5
                rot = 0
            elif w > 250 and h >= 50:
                txt = f"{label} ({dim_text})"
                fsize = 5.8
                rot = 0
            elif h > 250 and w >= 50:
                txt = f"{label} ({dim_text})"
                fsize = 5.8
                rot = 90
            else:
                txt = label
                fsize = 5.5
                rot = 0

            ax.text(
                x + w / 2.0, y + h / 2.0, txt,
                ha="center", va="center", fontsize=fsize, rotation=rot, color="#1A1A1A"
            )

    fig.suptitle(
        "Option B: 5'×5' Baltic Birch (1525 × 1525 mm) Cut Layouts — 3.2 mm Kerf",
        fontsize=14, fontweight="bold", y=0.98
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    print(f"Rendered cutting diagram: {output_path}")


if __name__ == "__main__":
    out_png = os.path.join(os.path.dirname(os.path.dirname(__file__)), "exports", "cut_sheets_5x5.png")
    render_cut_diagrams(out_png)
