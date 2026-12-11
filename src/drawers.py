# Copyright (C) 2026 Andrew Tyre
#
# This file is part of tool_drawers.
#
# tool_drawers is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

"""
Drawer subsystem for tool_drawers.

Parametric CAD models for the drawer carcass, drawer boxes, and drawer slides.
"""

import cadquery as cq

# ----------------------------------------------------------------------
# Parameters (Option B: 5'x5' Baltic Birch — 18 mm, 12 mm, 6 mm)
# ----------------------------------------------------------------------
CARCASS_WIDTH = 1067.6
CARCASS_HEIGHT = 640.2
CARCASS_DEPTH = 745.0          # Fits 2-up on 1525 mm sheet (2*745 + 3.2 = 1493.2)
CARCASS_THICKNESS = 18.0       # 18 mm (nominal 3/4") Baltic Birch
STRETCHER_WIDTH = 75.0         # 75 mm (~3") structural stretchers
DUST_THICKNESS = 6.0           # 6 mm (nominal 1/4") Baltic Birch back & dust caps
DUST_CAP_WIDTH = 505.0         # Fits 3-up on 1525 mm sheet inside 506.8 mm bays

SLIDE_LENGTH = 711.2           # 28" full-extension side-mount slides
SLIDE_THICKNESS = 12.7         # 1/2" side clearance per slide
SLIDE_HEIGHT = 45.0            # standard full-extension height

DRAWER_WALL_THICKNESS = 12.0   # 12 mm (nominal 1/2") Baltic Birch
DRAWER_BOTTOM_THICKNESS = 12.0
FALSE_FRONT_THICKNESS = 12.0

BAY_WIDTH = (CARCASS_WIDTH - 3 * CARCASS_THICKNESS) / 2.0        # 506.8 mm
BAY_CENTER_X = CARCASS_THICKNESS / 2.0 + BAY_WIDTH / 2.0         # 262.4 mm
DRAWER_BOX_WIDTH = BAY_WIDTH - 2 * SLIDE_THICKNESS               # 481.4 mm
DRAWER_BOX_DEPTH = SLIDE_LENGTH                                  # 711.2 mm
DRAWER_INT_WIDTH = DRAWER_BOX_WIDTH - 2 * DRAWER_WALL_THICKNESS  # 457.4 mm

TOP_RAIL_HEIGHT = CARCASS_THICKNESS + DUST_THICKNESS             # 24.0 mm
BOT_RAIL_HEIGHT = CARCASS_THICKNESS + DUST_THICKNESS             # 24.0 mm
BAY1_OPENING_HEIGHT = CARCASS_HEIGHT - TOP_RAIL_HEIGHT - BOT_RAIL_HEIGHT  # 592.2 mm

# Heights ordered from bottom-up (Deepest at bottom, shallowest at top: 22U, 14U, 12U, 8U, 6U)
DRAWER_HEIGHTS = [172.0, 116.0, 102.0, 75.0, 65.0]
REVEAL = 3.0  # Uniform 3 mm vertical reveals; 1.5 mm left/right reveals
VERTICAL_GAP = (BAY1_OPENING_HEIGHT - sum(DRAWER_HEIGHTS)) / (len(DRAWER_HEIGHTS) + 1)


def make_carcass_structural() -> cq.Workplane:
    """
    Creates the 18 mm Baltic Birch structural carcass frame:
      - 3 full-height vertical panels (left, center divider, right)
      - 1 solid floor panel for the open right bay
      - 6 structural stretchers (Bay 1 top/bottom front & rear, Bay 2 top front & rear)
    """
    parts = []

    # 3 full-height verticals (18.0 x 745.0 x 640.2)
    vert_panel = cq.Workplane("XY").box(CARCASS_THICKNESS, CARCASS_DEPTH, CARCASS_HEIGHT)
    left_x = -CARCASS_WIDTH / 2.0 + CARCASS_THICKNESS / 2.0
    right_x = CARCASS_WIDTH / 2.0 - CARCASS_THICKNESS / 2.0
    center_x = 0.0

    parts.append(vert_panel.translate((left_x, 0, 0)))
    parts.append(vert_panel.translate((center_x, 0, 0)))
    parts.append(vert_panel.translate((right_x, 0, 0)))

    # Right-Bay solid floor (506.8 x 745.0 x 18.0) at bottom of Bay 2
    right_floor = cq.Workplane("XY").box(BAY_WIDTH, CARCASS_DEPTH, CARCASS_THICKNESS)
    right_floor_z = -CARCASS_HEIGHT / 2.0 + CARCASS_THICKNESS / 2.0
    parts.append(right_floor.translate((BAY_CENTER_X, 0, right_floor_z)))

    # 6 structural stretchers (506.8 x 75.0 x 18.0)
    stretcher = cq.Workplane("XY").box(BAY_WIDTH, STRETCHER_WIDTH, CARCASS_THICKNESS)
    y_front = -CARCASS_DEPTH / 2.0 + STRETCHER_WIDTH / 2.0
    y_rear = CARCASS_DEPTH / 2.0 - STRETCHER_WIDTH / 2.0
    z_top = CARCASS_HEIGHT / 2.0 - DUST_THICKNESS - CARCASS_THICKNESS / 2.0
    z_bot = -CARCASS_HEIGHT / 2.0 + DUST_THICKNESS + CARCASS_THICKNESS / 2.0

    # Bay 1 top & bottom stretchers
    for y_pos in (y_front, y_rear):
        parts.append(stretcher.translate((-BAY_CENTER_X, y_pos, z_top)))
        parts.append(stretcher.translate((-BAY_CENTER_X, y_pos, z_bot)))

    # Bay 2 top stretchers
    for y_pos in (y_front, y_rear):
        parts.append(stretcher.translate((BAY_CENTER_X, y_pos, z_top)))

    comp = cq.Compound.makeCompound([p.val() for p in parts])
    return cq.Workplane(comp)


def make_carcass_dust_shell() -> cq.Workplane:
    """
    Creates the 6 mm Baltic Birch dust-proof enclosure:
      - 1-piece full back panel flush on rear face
      - Bay 1 & Bay 2 top dust caps sitting atop the top stretchers
      - Bay 1 bottom dust cap sitting below the bottom stretchers
    """
    parts = []

    # Full 1-piece Back Panel (1067.6 x 6.0 x 640.2)
    back = cq.Workplane("XY").box(CARCASS_WIDTH, DUST_THICKNESS, CARCASS_HEIGHT)
    back_y = CARCASS_DEPTH / 2.0 + DUST_THICKNESS / 2.0
    parts.append(back.translate((0, back_y, 0)))

    # Top and bottom bay dust caps (505.0 x 745.0 x 6.0)
    cap = cq.Workplane("XY").box(DUST_CAP_WIDTH, CARCASS_DEPTH, DUST_THICKNESS)
    z_top_cap = CARCASS_HEIGHT / 2.0 - DUST_THICKNESS / 2.0
    z_bot_cap = -CARCASS_HEIGHT / 2.0 + DUST_THICKNESS / 2.0

    parts.append(cap.translate((-BAY_CENTER_X, 0, z_top_cap)))
    parts.append(cap.translate((BAY_CENTER_X, 0, z_top_cap)))
    parts.append(cap.translate((-BAY_CENTER_X, 0, z_bot_cap)))

    comp = cq.Compound.makeCompound([p.val() for p in parts])
    return cq.Workplane(comp)


def make_carcass() -> cq.Workplane:
    """
    Creates the complete carcass (18 mm structural frame + 6 mm dust shell).
    """
    struct = make_carcass_structural()
    dust = make_carcass_dust_shell()
    comp = cq.Compound.makeCompound([struct.val(), dust.val()])
    return cq.Workplane(comp)


def make_drawer_box(width: float, depth: float, height: float) -> cq.Workplane:
    """
    Creates a simple drawer box using butt joints and flush bottom.
    """
    parts = []
    wall_h = height - DRAWER_BOTTOM_THICKNESS
    z_offset = DRAWER_BOTTOM_THICKNESS / 2.0

    # Sides (run full depth)
    side = cq.Workplane("XY").box(DRAWER_WALL_THICKNESS, depth, wall_h)
    parts.append(side.translate((-width / 2 + DRAWER_WALL_THICKNESS / 2, 0, z_offset)))
    parts.append(side.translate((width / 2 - DRAWER_WALL_THICKNESS / 2, 0, z_offset)))

    # Front and Back (fit between sides)
    fb_width = width - 2 * DRAWER_WALL_THICKNESS
    fb = cq.Workplane("XY").box(fb_width, DRAWER_WALL_THICKNESS, wall_h)
    parts.append(fb.translate((0, -depth / 2 + DRAWER_WALL_THICKNESS / 2, z_offset)))
    parts.append(fb.translate((0, depth / 2 - DRAWER_WALL_THICKNESS / 2, z_offset)))

    # Bottom
    bottom = cq.Workplane("XY").box(width, depth, DRAWER_BOTTOM_THICKNESS)
    parts.append(bottom.translate((0, 0, -height / 2 + DRAWER_BOTTOM_THICKNESS / 2)))

    comp = cq.Compound.makeCompound([p.val() for p in parts])
    return cq.Workplane(comp)


def make_slide() -> cq.Workplane:
    """Bounding box for a drawer slide."""
    return cq.Workplane("XY").box(SLIDE_THICKNESS, SLIDE_LENGTH, SLIDE_HEIGHT)


def compute_bay_layout() -> list[dict]:
    """
    Computes exact vertical positions and false-front heights for Bay 1 drawers
    so that false fronts cover all drawer boxes and maintain uniform 3 mm reveals.
    """
    z0 = -CARCASS_HEIGHT / 2.0 + BOT_RAIL_HEIGHT
    z1 = CARCASS_HEIGHT / 2.0 - TOP_RAIL_HEIGHT

    box_intervals = []
    curr_z = z0 + VERTICAL_GAP
    for dh in DRAWER_HEIGHTS:
        box_intervals.append((curr_z, curr_z + dh))
        curr_z += dh + VERTICAL_GAP

    layout = []
    n = len(DRAWER_HEIGHTS)
    for i, (b_bot, b_top) in enumerate(box_intervals):
        dh = DRAWER_HEIGHTS[i]
        if i == 0:
            f_bot = z0 + REVEAL
        else:
            mid_below = 0.5 * (box_intervals[i - 1][1] + b_bot)
            f_bot = mid_below + REVEAL / 2.0

        if i == n - 1:
            f_top = z1 - REVEAL
        else:
            mid_above = 0.5 * (b_top + box_intervals[i + 1][0])
            f_top = mid_above - REVEAL / 2.0

        ff_h = round(f_top - f_bot, 1)
        ff_z_center = 0.5 * (f_bot + f_top)
        box_z_center = 0.5 * (b_bot + b_top)

        layout.append({
            "drawer_num": n - i,  # 5 (bottom) down to 1 (top)
            "box_h": dh,
            "inside_h": dh - DRAWER_BOTTOM_THICKNESS,
            "box_z_center": box_z_center,
            "ff_h": ff_h,
            "ff_z_center": ff_z_center,
        })

    return layout


def assemble_bay_parts(
    build_left: bool = True,
    build_right: bool = False,
) -> tuple[cq.Workplane, cq.Workplane, cq.Workplane]:
    """
    Creates left and/or right bays of drawers, false fronts, and slides as
    separate Workplane Compounds: (boxes_wp, fronts_wp, slides_wp).
    """
    box_parts = []
    front_parts = []
    slide_parts = []

    bays_to_build = []
    if build_left:
        bays_to_build.append(-BAY_CENTER_X)
    if build_right:
        bays_to_build.append(BAY_CENTER_X)

    y_drawer_box_center = -CARCASS_DEPTH / 2.0 + FALSE_FRONT_THICKNESS + DRAWER_BOX_DEPTH / 2.0
    front_y = -CARCASS_DEPTH / 2.0 + FALSE_FRONT_THICKNESS / 2.0
    front_width = BAY_WIDTH - REVEAL  # 1.5 mm reveal on left and right

    layout = compute_bay_layout()

    for bay_x in bays_to_build:
        for item in layout:
            dh = item["box_h"]
            drawer_z = item["box_z_center"]

            # Drawer box
            drawer = make_drawer_box(DRAWER_BOX_WIDTH, DRAWER_BOX_DEPTH, dh)
            box_parts.append(drawer.translate((bay_x, y_drawer_box_center, drawer_z)))

            # False front
            front = cq.Workplane("XY").box(front_width, FALSE_FRONT_THICKNESS, item["ff_h"])
            front_parts.append(front.translate((bay_x, front_y, item["ff_z_center"])))

            # Slides
            slide = make_slide()
            slide_left_x = bay_x - DRAWER_BOX_WIDTH / 2.0 - SLIDE_THICKNESS / 2.0
            slide_right_x = bay_x + DRAWER_BOX_WIDTH / 2.0 + SLIDE_THICKNESS / 2.0
            slide_parts.append(slide.translate((slide_left_x, y_drawer_box_center, drawer_z)))
            slide_parts.append(slide.translate((slide_right_x, y_drawer_box_center, drawer_z)))

    def to_wp(plist: list[cq.Workplane]) -> cq.Workplane:
        if not plist:
            return cq.Workplane("XY")
        return cq.Workplane(cq.Compound.makeCompound([p.val() for p in plist]))

    return to_wp(box_parts), to_wp(front_parts), to_wp(slide_parts)


def assemble_bays(build_left: bool = True, build_right: bool = False) -> cq.Workplane:
    """
    Creates left and/or right bays of drawers and slides, with false fronts.
    """
    boxes, fronts, slides = assemble_bay_parts(build_left=build_left, build_right=build_right)
    solids = []
    for wp in (boxes, fronts, slides):
        val = wp.val()
        if val is not None and len(val.Solids()) > 0:
            solids.append(val)
    if not solids:
        return cq.Workplane("XY")
    return cq.Workplane(cq.Compound.makeCompound(solids))


if __name__ == '__main__':
    c = make_carcass()
    b = assemble_bays(build_left=True, build_right=False)

    print(f"Bay width: {BAY_WIDTH:.1f} mm | Drawer box: {DRAWER_BOX_WIDTH:.1f} x {DRAWER_BOX_DEPTH:.1f} mm")
    print(f"Drawer interior: {DRAWER_INT_WIDTH:.1f} mm W x {DRAWER_BOX_DEPTH - 2 * DRAWER_WALL_THICKNESS:.1f} mm D")
    print(f"Rear clearance behind box: {CARCASS_DEPTH - FALSE_FRONT_THICKNESS - DRAWER_BOX_DEPTH:.1f} mm")
    for item in compute_bay_layout():
        print(
            f"  Drawer {item['drawer_num']}: box_h={item['box_h']:.1f} mm "
            f"(inside={item['inside_h']:.1f} mm), ff_h={item['ff_h']:.1f} mm"
        )

    import os
    export_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "exports")
    os.makedirs(export_dir, exist_ok=True)

    out_step = os.path.join(export_dir, "drawers_subsystem.step")
    comp = cq.Compound.makeCompound([c.val(), b.val()])
    cq.exporters.export(cq.Workplane(comp), out_step)
    print(f"Exported {out_step}")
