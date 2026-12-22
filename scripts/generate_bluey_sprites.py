#!/usr/bin/env python3
"""Generates 18 hilarious, expressive 'Bluey'-style 2D cartoon mouse sprites
at 512x512 native RGBA transparency using PyCairo.

Art direction:
- Rounded rectangular/capsule friendly silhouette (modern Australian 2D cartoon vibe)
- Soft deep navy-indigo outlines (#2F3A56) with round caps/joins (never harsh black)
- Cheerful pastel blue/periwinkle + cream + rosy pink color blocking with darker blue patches
- Giant overlapping expressive white oval eyes + floating chunky eyebrows
- Connected stubby Bluey limbs + exaggerated comedic poses across all 18 animation frames
"""

import argparse
import math
import sys
from pathlib import Path
import cairo

SIZE = 512
BASELINE_Y = 470

# --- Bluey-inspired Pastel Palette ---
C_OUTLINE = (0.184, 0.227, 0.337, 1.0)      # #2F3A56 warm deep indigo-navy
C_FUR = (0.533, 0.718, 0.894, 1.0)          # #88B7E4 cheerful pastel sky-blue
C_FUR_DARK = (0.325, 0.490, 0.710, 1.0)     # #537DB5 classic Heeler-style patch blue
C_FUR_SHADOW = (0.435, 0.620, 0.812, 1.0)   # #6F9ECF subtle soft shading
C_CREAM = (0.984, 0.918, 0.824, 1.0)        # #FBEAD2 cozy warm cream belly/muzzle
C_PINK = (0.949, 0.616, 0.690, 1.0)         # #F29DB0 soft ear/tail pink
C_NOSE = (0.875, 0.435, 0.545, 1.0)         # #DF6F8B rosy nose
C_BLUSH = (0.976, 0.569, 0.541, 0.55)       # soft warm cheek blush
C_WHITE = (1.0, 1.0, 1.0, 1.0)
C_MOUTH = (0.560, 0.200, 0.280, 1.0)        # deep berry mouth interior
C_TONGUE = (0.960, 0.520, 0.600, 1.0)       # bright cartoon tongue
C_CHEESE = (1.0, 0.835, 0.310, 1.0)         # #FFD54F bright cheddar
C_CHEESE_SIDE = (0.920, 0.665, 0.165, 1.0)  # #EBAA2A warm cheese side
C_CHEESE_HOLE = (0.830, 0.560, 0.120, 1.0)
C_BUBBLE = (0.760, 0.925, 1.0, 0.64)        # translucent cartoon sleep/soap bubble
C_SHOCK = (1.0, 0.84, 0.28, 1.0)            # comic shock accent
C_MUG = (0.890, 0.340, 0.340, 1.0)          # cozy red coffee mug / jetpack
C_SILVER = (0.820, 0.860, 0.910, 1.0)       # metallic silver prop accent
C_FLAME = (1.0, 0.560, 0.160, 1.0)          # warm jetpack flame orange
C_MINT = (0.480, 0.880, 0.720, 1.0)         # cheerful laptop/screen mint


def set_rgba(ctx, c):
    ctx.set_source_rgba(*c)


def stroke_fill(ctx, fill_color, lw=7.5, outline=C_OUTLINE):
    set_rgba(ctx, fill_color)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    set_rgba(ctx, outline)
    ctx.stroke()


def draw_oval(ctx, cx, cy, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, math.tau)
    ctx.restore()


def draw_rounded_rect(ctx, x, y, w, h, r):
    r = min(r, w / 2.0, h / 2.0)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def draw_tail(ctx, x0, y0, style="curly"):
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)

    def trace():
        ctx.new_path()
        ctx.move_to(x0, y0)
        if style == "curly":
            ctx.curve_to(x0 - 55, y0 + 18, x0 - 95, y0 - 25, x0 - 65, y0 - 55)
            ctx.curve_to(x0 - 45, y0 - 75, x0 - 25, y0 - 48, x0 - 48, y0 - 38)
        elif style == "up_wiggly":
            ctx.curve_to(x0 - 25, y0 - 38, x0 - 5, y0 - 92, x0 - 46, y0 - 118)
            ctx.curve_to(x0 - 68, y0 - 132, x0 - 80, y0 - 104, x0 - 58, y0 - 94)
        elif style == "walk_high":
            ctx.curve_to(x0 - 55, y0 - 10, x0 - 95, y0 - 48, x0 - 78, y0 - 74)
        elif style == "walk_low":
            ctx.curve_to(x0 - 58, y0 + 20, x0 - 96, y0 - 5, x0 - 82, y0 - 28)
        elif style == "flat_sleep":
            ctx.curve_to(x0 - 46, y0 + 14, x0 - 92, y0 + 14, x0 - 108, y0 - 12)
            ctx.curve_to(x0 - 116, y0 - 26, x0 - 92, y0 - 30, x0 - 88, y0 - 12)
        elif style == "shock":
            ctx.curve_to(x0 - 45, y0 - 12, x0 - 85, y0 - 28, x0 - 106, y0 - 10)

    trace()
    set_rgba(ctx, C_OUTLINE)
    ctx.set_line_width(22.0)
    ctx.stroke()
    trace()
    set_rgba(ctx, C_PINK)
    ctx.set_line_width(10.5)
    ctx.stroke()
    ctx.restore()


def draw_ear(ctx, cx, cy, rx, ry, rot=0.0, is_far=False, folded=False):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    if folded:
        ctx.scale(1.0, 0.72)

    draw_oval(ctx, 0, 0, rx, ry)
    stroke_fill(ctx, C_FUR_DARK if is_far else C_FUR, lw=7.5)

    draw_oval(ctx, 4 if not is_far else -2, 4, rx * 0.66, ry * 0.68)
    set_rgba(ctx, C_PINK)
    ctx.fill()

    ctx.new_path()
    ctx.arc(4, 14, rx * 0.34, math.pi * 1.15, math.pi * 1.85)
    ctx.set_line_width(4.5)
    set_rgba(ctx, C_OUTLINE)
    ctx.stroke()
    ctx.restore()


def draw_arm(ctx, x1, y1, x2, y2, thickness=21.0, paw_color=C_CREAM, fur_color=C_FUR, paw_r=15.0):
    """Cute Bluey-style stubby capsule arm with a rounded cream paw."""
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)

    ctx.new_path()
    ctx.move_to(x1, y1)
    ctx.line_to(x2, y2)
    set_rgba(ctx, C_OUTLINE)
    ctx.set_line_width(thickness + 12.5)
    ctx.stroke()

    ctx.new_path()
    ctx.move_to(x1, y1)
    ctx.line_to(x2, y2)
    set_rgba(ctx, fur_color)
    ctx.set_line_width(thickness)
    ctx.stroke()

    draw_oval(ctx, x2, y2, paw_r, paw_r * 0.85)
    stroke_fill(ctx, paw_color, lw=6.2)
    ctx.restore()


def draw_leg_and_foot(ctx, hip_x, hip_y, foot_x, foot_y, foot_rot=0.0,
                      fur_color=C_FUR, thickness=25.0):
    """Draw a connected Bluey-style stubby blue leg ending in a cute cream foot."""
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)

    # Connected leg shaft
    ctx.new_path()
    ctx.move_to(hip_x, hip_y)
    ctx.line_to(foot_x, foot_y - 4)
    set_rgba(ctx, C_OUTLINE)
    ctx.set_line_width(thickness + 13.0)
    ctx.stroke()

    ctx.new_path()
    ctx.move_to(hip_x, hip_y)
    ctx.line_to(foot_x, foot_y - 4)
    set_rgba(ctx, fur_color)
    ctx.set_line_width(thickness)
    ctx.stroke()

    # Rounded cream foot
    ctx.translate(foot_x, foot_y)
    ctx.rotate(foot_rot)
    draw_oval(ctx, 10, 0, 27, 14)
    stroke_fill(ctx, C_CREAM, lw=6.5)
    ctx.set_line_width(3.8)
    set_rgba(ctx, C_OUTLINE)
    ctx.move_to(25, -4)
    ctx.line_to(34, -3)
    ctx.move_to(23, 4)
    ctx.line_to(33, 5)
    ctx.stroke()
    ctx.restore()


def draw_bluey_eyes(ctx, cx, cy, mode="open", pupil_dx=4.0, pupil_dy=0.0,
                    brow_mode="happy", eye_scale=1.0):
    """Iconic Bluey huge overlapping white oval eyes & floating thick eyebrows."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(eye_scale, eye_scale)

    e_left = (-20, 0, 21, 27)
    e_right = (18, -2, 18, 25)

    if mode in ("open", "wide", "side", "squint_focus", "dizzy"):
        for idx, (ex, ey, rx, ry) in enumerate((e_right, e_left)):
            if mode == "wide":
                rx *= 1.18
                ry *= 1.22
            elif mode == "squint_focus":
                ry *= 0.72
            draw_oval(ctx, ex, ey, rx, ry)
            stroke_fill(ctx, C_WHITE, lw=6.2)

            prx = 4.4 if mode == "wide" else 8.0
            pry = 5.4 if mode == "wide" else 11.5
            px = ex + (pupil_dx if mode != "dizzy" else (6 if idx == 0 else -5))
            py = ey + (pupil_dy if mode != "dizzy" else (-7 if idx == 0 else 7))
            draw_oval(ctx, px, py, prx, pry)
            set_rgba(ctx, C_OUTLINE)
            ctx.fill()

            if mode != "wide":
                draw_oval(ctx, px - 2.5, py - 4.0, 3.0, 3.6)
                set_rgba(ctx, C_WHITE)
                ctx.fill()
            else:
                draw_oval(ctx, px - 1.2, py - 1.5, 1.6, 1.8)
                set_rgba(ctx, C_WHITE)
                ctx.fill()

    elif mode == "happy_closed":
        ctx.set_line_width(7.0)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        set_rgba(ctx, C_OUTLINE)
        for (ex, ey) in ((-20, 2), (18, 0)):
            ctx.new_path()
            ctx.arc(ex, ey + 7, 15, math.pi * 1.15, math.pi * 1.85)
            ctx.stroke()

    elif mode == "sleep_closed":
        ctx.set_line_width(6.8)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        set_rgba(ctx, C_OUTLINE)
        for (ex, ey) in ((-18, 2), (18, 2)):
            ctx.new_path()
            ctx.arc(ex, ey - 4, 14, math.pi * 0.15, math.pi * 0.85)
            ctx.stroke()

    elif mode == "yawn_squeeze":
        ctx.set_line_width(7.0)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        set_rgba(ctx, C_OUTLINE)
        ctx.move_to(-32, -9)
        ctx.line_to(-12, 1)
        ctx.line_to(-32, 11)
        ctx.move_to(30, -10)
        ctx.line_to(12, 0)
        ctx.line_to(30, 10)
        ctx.stroke()

    def draw_brow(bx, by, rot, w=26, h=11):
        ctx.save()
        ctx.translate(bx, by)
        ctx.rotate(rot)
        draw_rounded_rect(ctx, -w / 2, -h / 2, w, h, h / 2)
        stroke_fill(ctx, C_FUR_DARK, lw=5.5)
        ctx.restore()

    if brow_mode == "happy":
        draw_brow(-23, -39, -0.18)
        draw_brow(18, -41, 0.15)
    elif brow_mode == "high_curious":
        draw_brow(-24, -47, -0.28)
        draw_brow(19, -45, 0.25)
    elif brow_mode == "suspicious":
        draw_brow(-23, -44, -0.22)
        draw_brow(19, -35, -0.15)
    elif brow_mode == "focus":
        draw_brow(-21, -28, 0.26)
        draw_brow(18, -28, -0.26)
    elif brow_mode == "shock":
        draw_brow(-24, -56, -0.35, w=28, h=12)
        draw_brow(22, -58, 0.35, w=28, h=12)
    elif brow_mode == "relaxed":
        draw_brow(-22, -30, -0.08)
        draw_brow(18, -32, 0.08)

    ctx.restore()


def draw_snout_and_mouth(ctx, cx, cy, mouth_mode="grin", cheek_puff=0.0,
                         nose_bubble=0.0, whisker_droop=0.0, snout_scale=1.0):
    """Cozy cream Bluey snout, cute pink button nose, whiskers & funny mouth."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(snout_scale, snout_scale)

    muzzle_rx = 46 + cheek_puff * 20
    muzzle_ry = 30 + cheek_puff * 13
    draw_oval(ctx, 8, 10, muzzle_rx, muzzle_ry)
    stroke_fill(ctx, C_CREAM, lw=6.5)

    if cheek_puff > 0.2:
        # Hilarious giant chipmunk-stuffed cheek bulges!
        draw_oval(ctx, -32, 18, 25 * cheek_puff, 21 * cheek_puff)
        stroke_fill(ctx, C_CREAM, lw=6.0)
        draw_oval(ctx, 45, 16, 21 * cheek_puff, 18 * cheek_puff)
        stroke_fill(ctx, C_CREAM, lw=6.0)

    draw_oval(ctx, -28 if cheek_puff > 0.2 else -26, 14, 14, 9)
    set_rgba(ctx, C_BLUSH)
    ctx.fill()
    draw_oval(ctx, 46 if cheek_puff > 0.2 else 44, 11, 11, 7)
    set_rgba(ctx, C_BLUSH)
    ctx.fill()

    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if mouth_mode == "grin":
        ctx.new_path()
        ctx.move_to(-14, 15)
        ctx.curve_to(4, 34, 34, 30, 44, 12)
        ctx.set_line_width(5.8)
        set_rgba(ctx, C_OUTLINE)
        ctx.stroke()
        draw_rounded_rect(ctx, 13, 21, 12, 12, 3)
        stroke_fill(ctx, C_WHITE, lw=4.2)

    elif mouth_mode == "big_laugh":
        ctx.new_path()
        ctx.move_to(-12, 14)
        ctx.curve_to(8, 18, 32, 16, 42, 10)
        ctx.curve_to(36, 40, -2, 42, -12, 14)
        ctx.close_path()
        stroke_fill(ctx, C_MOUTH, lw=5.5)
        draw_oval(ctx, 16, 30, 12, 6)
        set_rgba(ctx, C_TONGUE)
        ctx.fill()
        draw_rounded_rect(ctx, 12, 15, 11, 9, 2.5)
        stroke_fill(ctx, C_WHITE, lw=3.8)

    elif mouth_mode == "chomp_open":
        draw_oval(ctx, 20, 22, 24, 21)
        stroke_fill(ctx, C_MOUTH, lw=6.0)
        draw_oval(ctx, 20, 34, 14, 7)
        set_rgba(ctx, C_TONGUE)
        ctx.fill()
        draw_rounded_rect(ctx, 15, 2, 12, 11, 3)
        stroke_fill(ctx, C_WHITE, lw=4.0)

    elif mouth_mode == "stuffed_chew":
        ctx.new_path()
        ctx.move_to(0, 21)
        ctx.curve_to(9, 29, 18, 22, 18, 19)
        ctx.curve_to(18, 22, 27, 29, 36, 20)
        ctx.set_line_width(5.4)
        set_rgba(ctx, C_OUTLINE)
        ctx.stroke()

    elif mouth_mode == "tongue_out":
        ctx.new_path()
        ctx.move_to(-10, 18)
        ctx.curve_to(6, 26, 28, 24, 38, 16)
        ctx.set_line_width(5.4)
        set_rgba(ctx, C_OUTLINE)
        ctx.stroke()
        ctx.save()
        ctx.translate(28, 23)
        ctx.rotate(0.32)
        draw_oval(ctx, 0, 6, 11, 13)
        stroke_fill(ctx, C_TONGUE, lw=4.8)
        ctx.move_to(0, -1)
        ctx.line_to(0, 11)
        ctx.set_line_width(3.0)
        set_rgba(ctx, C_OUTLINE)
        ctx.stroke()
        ctx.restore()

    elif mouth_mode == "tiny_o":
        draw_oval(ctx, 18, 22, 9, 10)
        stroke_fill(ctx, C_MOUTH, lw=5.0)

    elif mouth_mode == "mega_yawn":
        draw_oval(ctx, 14, 24, 29, 32)
        stroke_fill(ctx, C_MOUTH, lw=6.5)
        draw_oval(ctx, 14, 44, 18, 10)
        set_rgba(ctx, C_TONGUE)
        ctx.fill()
        draw_oval(ctx, 14, 3, 5, 8)
        set_rgba(ctx, C_TONGUE)
        ctx.fill()

    elif mouth_mode == "shock_o":
        draw_oval(ctx, 16, 26, 20, 26)
        stroke_fill(ctx, C_MOUTH, lw=6.2)
        draw_oval(ctx, 16, 42, 11, 7)
        set_rgba(ctx, C_TONGUE)
        ctx.fill()

    elif mouth_mode == "sleep_smile":
        ctx.new_path()
        ctx.move_to(-4, 20)
        ctx.curve_to(8, 28, 22, 27, 30, 20)
        ctx.set_line_width(5.0)
        set_rgba(ctx, C_OUTLINE)
        ctx.stroke()

    elif mouth_mode == "sniff_scrunch":
        # Cute gentle curious smile while sniffing
        ctx.new_path()
        ctx.move_to(0, 17)
        ctx.curve_to(10, 25, 24, 24, 34, 16)
        ctx.set_line_width(4.8)
        set_rgba(ctx, C_OUTLINE)
        ctx.stroke()

    # Big cute glossy rosy-pink button nose
    draw_oval(ctx, 28, -4, 18, 14, rot=-0.12)
    stroke_fill(ctx, C_NOSE, lw=6.2)
    draw_oval(ctx, 32, -9, 6.5, 4.0, rot=-0.2)
    set_rgba(ctx, C_WHITE)
    ctx.fill()

    # Playful whiskers
    ctx.set_line_width(4.2)
    set_rgba(ctx, C_OUTLINE)
    for (wy, dy) in ((-2, -10), (5, 0), (12, 9)):
        ctx.move_to(46, wy)
        ctx.curve_to(62, wy + dy * 0.4, 74, wy + dy + whisker_droop, 84, wy + dy * 1.15 + whisker_droop)
        ctx.move_to(-20, wy + 2)
        ctx.curve_to(-38, wy + dy * 0.4, -50, wy + dy + whisker_droop, -58, wy + dy * 1.1 + whisker_droop)
    ctx.stroke()

    # Comical cartoon sleep nose-bubble!
    if nose_bubble > 0.0:
        br = 14 + 28 * nose_bubble
        bx = 44 + br * 0.82
        by = 4 - br * 0.25
        draw_oval(ctx, bx, by, br, br * 0.92)
        stroke_fill(ctx, C_BUBBLE, lw=4.5, outline=(0.35, 0.58, 0.78, 0.9))
        draw_oval(ctx, bx - br * 0.28, by - br * 0.28, br * 0.26, br * 0.18, rot=-0.4)
        set_rgba(ctx, (1.0, 1.0, 1.0, 0.85))
        ctx.fill()

    ctx.restore()


def draw_giant_cheese(ctx, cx, cy, rot=0.0, bitten=False, scale=1.0):
    """Draw a comically HUGE wedge of bright cartoon Swiss cheese."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.scale(scale, scale)

    # Top triangular surface (with clean vector bite notch if bitten!)
    ctx.new_path()
    ctx.move_to(-52, 18)
    if not bitten:
        ctx.line_to(12, -52)
        ctx.line_to(54, 10)
    else:
        ctx.line_to(-8, -30)
        # Cute scalloped cartoon chomp bite!
        ctx.curve_to(2, -16, 18, -16, 26, -28)
        ctx.line_to(54, 10)
    ctx.close_path()
    stroke_fill(ctx, C_CHEESE, lw=6.5)

    # Front thickness side
    ctx.new_path()
    ctx.move_to(-52, 18)
    ctx.line_to(54, 10)
    ctx.line_to(50, 44)
    ctx.line_to(-48, 48)
    ctx.close_path()
    stroke_fill(ctx, C_CHEESE_SIDE, lw=6.5)

    # Holes
    holes = [(-18, 28, 8.5), (14, 24, 10.5), (34, 32, 6.5), (-16, 4, 6.5), (24, -4, 7.0)]
    if not bitten:
        holes.append((4, -12, 9.0))
    for (hx, hy, hr) in holes:
        draw_oval(ctx, hx, hy, hr, hr * 0.82)
        set_rgba(ctx, C_CHEESE_HOLE)
        ctx.fill()

    ctx.restore()


def draw_upright_body(ctx, cx, cy, bw=158, bh=232, tilt=0.0, squash_x=1.0, squash_y=1.0):
    """Signature Bluey rounded-block/marshmallow upright mouse body."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(tilt)
    ctx.scale(squash_x, squash_y)

    draw_rounded_rect(ctx, -bw / 2, -bh / 2, bw, bh, 72)
    stroke_fill(ctx, C_FUR, lw=8.0)

    ctx.save()
    draw_rounded_rect(ctx, -bw / 2 + 4, -bh / 2 + 4, bw - 8, bh - 8, 68)
    ctx.clip()

    draw_oval(ctx, -44, -64, 56, 52, rot=-0.2)
    set_rgba(ctx, C_FUR_DARK)
    ctx.fill()

    draw_oval(ctx, -68, 52, 42, 46, rot=0.15)
    set_rgba(ctx, C_FUR_DARK)
    ctx.fill()

    draw_oval(ctx, 18, 56, 58, 72)
    set_rgba(ctx, C_CREAM)
    ctx.fill()

    draw_oval(ctx, -70, 96, 52, 34)
    set_rgba(ctx, C_FUR_SHADOW)
    ctx.fill()

    ctx.restore()
    ctx.restore()


def draw_comic_sparkle(ctx, cx, cy, r=10.0, color=C_WHITE):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.new_path()
    ctx.move_to(0, -r)
    ctx.curve_to(0, -r * 0.25, r * 0.25, 0, r, 0)
    ctx.curve_to(r * 0.25, 0, 0, r * 0.25, 0, r)
    ctx.curve_to(0, r * 0.25, -r * 0.25, 0, -r, 0)
    ctx.curve_to(-r * 0.25, 0, 0, -r * 0.25, 0, -r)
    ctx.close_path()
    stroke_fill(ctx, color, lw=3.2)
    ctx.restore()


def draw_mini_laptop(ctx, cx, cy, screen_glow=False):
    """Cute cartoon mini-laptop with a tiny golden cheese emblem."""
    ctx.save()
    ctx.translate(cx, cy)
    # Screen back angled slightly toward the mouse
    ctx.new_path()
    ctx.move_to(12, -52)
    ctx.line_to(78, -62)
    ctx.line_to(62, 10)
    ctx.line_to(-2, 14)
    ctx.close_path()
    stroke_fill(ctx, C_SILVER, lw=6.0)
    # Tiny golden cheese triangle logo on laptop lid!
    ctx.new_path()
    ctx.move_to(26, -20)
    ctx.line_to(46, -34)
    ctx.line_to(50, -14)
    ctx.close_path()
    stroke_fill(ctx, C_CHEESE, lw=3.2)
    # Keyboard base deck
    ctx.new_path()
    ctx.move_to(-52, 16)
    ctx.line_to(58, 10)
    ctx.line_to(64, 24)
    ctx.line_to(-46, 30)
    ctx.close_path()
    stroke_fill(ctx, C_FUR_DARK, lw=6.0)
    # Faint mint glow spill above keys
    if screen_glow:
        draw_oval(ctx, 2, -2, 26, 12)
        set_rgba(ctx, (0.45, 0.95, 0.75, 0.35))
        ctx.fill()
    ctx.restore()


def draw_nerd_glasses(ctx, cx, cy):
    """Cute rectangular cartoon nerd glasses for the Hacker mouse."""
    ctx.save()
    ctx.translate(cx, cy)
    for (gx, gy, gw, gh) in ((-22, 0, 34, 24), (19, -2, 30, 22)):
        draw_rounded_rect(ctx, gx - gw / 2, gy - gh / 2, gw, gh, 7)
        stroke_fill(ctx, (0.65, 0.94, 1.0, 0.32), lw=5.2)
    # Bridge
    ctx.new_path()
    ctx.move_to(-5, -1)
    ctx.line_to(4, -2)
    ctx.set_line_width(5.2)
    set_rgba(ctx, C_OUTLINE)
    ctx.stroke()
    ctx.restore()


def draw_coffee_mug(ctx, cx, cy, rot=0.0):
    """Cozy red mini coffee mug with cream stripe."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    # Handle
    ctx.new_path()
    ctx.arc(24, 0, 13, -math.pi * 0.45, math.pi * 0.45)
    ctx.set_line_width(11.0)
    set_rgba(ctx, C_OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(5.0)
    set_rgba(ctx, C_MUG)
    ctx.stroke()
    # Cup body
    draw_rounded_rect(ctx, -24, -24, 48, 52, 10)
    stroke_fill(ctx, C_MUG, lw=5.8)
    # Cute cream band + tiny heart
    draw_rounded_rect(ctx, -21, -6, 42, 16, 4)
    set_rgba(ctx, C_CREAM)
    ctx.fill()
    # Dark coffee rim at top
    draw_oval(ctx, 0, -21, 19, 6)
    stroke_fill(ctx, (0.36, 0.21, 0.13, 1.0), lw=4.0)
    ctx.restore()


def draw_jetpack(ctx, cx, cy, rot=0.0, big_flame=False):
    """Cute red & silver twin-nozzle cartoon jetpack with bright exhaust flames."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    # Flame shooting backward/downward from nozzle!
    fl = 82 if big_flame else 54
    fw = 28 if big_flame else 20
    ctx.new_path()
    ctx.move_to(-18, 42)
    ctx.curve_to(-fw, 42 + fl * 0.55, -8, 42 + fl, 0, 42 + fl + 10)
    ctx.curve_to(10, 42 + fl, fw, 42 + fl * 0.55, 18, 42)
    ctx.close_path()
    stroke_fill(ctx, C_FLAME, lw=5.0)
    ctx.new_path()
    ctx.move_to(-10, 42)
    ctx.curve_to(-12, 42 + fl * 0.45, 0, 42 + fl * 0.72, 0, 42 + fl * 0.72)
    ctx.curve_to(0, 42 + fl * 0.72, 12, 42 + fl * 0.45, 10, 42)
    ctx.close_path()
    set_rgba(ctx, C_CHEESE)
    ctx.fill()

    # Nozzle cone
    ctx.new_path()
    ctx.move_to(-16, 30)
    ctx.line_to(16, 30)
    ctx.line_to(22, 46)
    ctx.line_to(-22, 46)
    ctx.close_path()
    stroke_fill(ctx, C_FUR_DARK, lw=5.2)

    # Twin red & silver canister tank
    draw_rounded_rect(ctx, -26, -42, 52, 76, 22)
    stroke_fill(ctx, C_MUG, lw=6.2)
    draw_rounded_rect(ctx, -23, -12, 46, 18, 5)
    set_rgba(ctx, C_SILVER)
    ctx.fill()
    ctx.restore()


# ============================================================================
# 38 HILARIOUS BLUEY-STYLE POSES (22 BASE + 16 FUN EXTRA SCENES)
# ============================================================================

def render_pose(name: str, out_path: Path):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, SIZE, SIZE)
    ctx = cairo.Context(surface)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    if name in ("idle_open", "idle_blink"):
        bx, by = 248, 294
        draw_tail(ctx, bx - 68, by + 90, "curly")
        draw_ear(ctx, bx + 54, by - 118, 46, 50, rot=0.35, is_far=True)
        draw_arm(ctx, bx + 56, by + 16, bx + 98, by + 54, 20, C_CREAM, C_FUR_DARK, 14)
        # Connected stubby Bluey legs firmly planted on BASELINE_Y
        draw_leg_and_foot(ctx, bx + 32, by + 92, bx + 34, BASELINE_Y - 16, 0.0, C_FUR_DARK)
        draw_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0, C_FUR)
        draw_upright_body(ctx, bx, by, bw=164, bh=232)
        draw_ear(ctx, bx - 62, by - 114, 54, 58, rot=-0.32)
        draw_arm(ctx, bx - 54, by + 20, bx - 22, by + 66, 22, C_CREAM, C_FUR, 15)
        if name == "idle_open":
            draw_bluey_eyes(ctx, bx + 20, by - 54, mode="open", pupil_dx=5, pupil_dy=-1, brow_mode="happy")
            draw_snout_and_mouth(ctx, bx + 28, by - 8, mouth_mode="grin")
        else:
            draw_bluey_eyes(ctx, bx + 20, by - 54, mode="happy_closed", brow_mode="relaxed")
            draw_snout_and_mouth(ctx, bx + 28, by - 8, mouth_mode="grin")

    elif name in ("sniff_1", "sniff_2"):
        # Cute curious forward-leaning sniffing pose — head, eyes & snout in the
        # EXACT same rotated body frame so there is ZERO gap and zero angry look!
        is_alt = (name == "sniff_2")
        bx, by = 226, 332 + (6 if is_alt else 0)
        lean = 0.72 if is_alt else 0.58

        draw_tail(ctx, bx - 78, by + 34, "up_wiggly")
        # Connected hind legs planted firmly on BASELINE_Y
        draw_leg_and_foot(ctx, bx - 48, by + 64, bx - 64, BASELINE_Y - 16, -0.04, C_FUR_DARK, 24)
        draw_leg_and_foot(ctx, bx - 18, by + 70, bx - 20, BASELINE_Y - 14, 0.04, C_FUR, 25)

        # Draw far ear, body, near ear, eyes & snout inside ONE unified tilted body transform
        ctx.save()
        ctx.translate(bx, by)
        ctx.rotate(lean)

        # Far ear & far front paw reaching gently toward the floor
        draw_ear(ctx, 50, -114, 44, 48, rot=0.22, is_far=True)
        draw_arm(ctx, 48, 8, 96, 56, 19, C_CREAM, C_FUR_DARK, 14)

        # Rounded Bluey body
        draw_upright_body(ctx, 0, 0, bw=158, bh=224)

        # Near ear perked curiously forward
        draw_ear(ctx, -56, -110, 52, 56, rot=-0.18 + (0.08 if is_alt else 0.0))

        # Near front paw resting sweetly near floor/chest
        draw_arm(ctx, -38, 22, 28, 72, 21, C_CREAM, C_FUR, 15)

        # Friendly, big bright curious eyes looking down at the ground + happy raised brows!
        draw_bluey_eyes(
            ctx, 20, -52,
            mode="open",
            pupil_dx=7, pupil_dy=6,
            brow_mode="high_curious" if not is_alt else "happy",
            eye_scale=0.96,
        )
        # Seamlessly attached snout right on the face (same coordinates as idle_open!)
        draw_snout_and_mouth(
            ctx, 28, -8 + (2 if is_alt else 0),
            mouth_mode="tiny_o" if is_alt else "sniff_scrunch",
            snout_scale=0.96,
        )
        ctx.restore()

        # Soft playful scent wisps rising gently from the floor near her rosy nose
        ctx.set_line_width(4.0)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        set_rgba(ctx, (0.45, 0.74, 0.96, 0.85))
        for i in range(2):
            sx = bx + 114 + i * 15
            sy = BASELINE_Y - 18 - (6 if is_alt else 0)
            ctx.move_to(sx, sy)
            ctx.curve_to(sx - 7, sy - 13, sx + 9, sy - 24, sx - 1, sy - 35)
        ctx.stroke()

    elif name in ("walk_1", "walk_2", "walk_3", "walk_4"):
        # Goofy joyful Bluey-style bouncy marching strut with connected legs!
        phase = int(name[-1])
        bounce = {1: -8, 2: 2, 3: -6, 4: -14}[phase]
        tilt = {1: 0.09, 2: 0.02, 3: 0.07, 4: -0.04}[phase]
        bx, by = 248, 286 + bounce

        draw_tail(ctx, bx - 68, by + 84, "walk_high" if phase in (1, 4) else "walk_low")
        draw_ear(ctx, bx + 56, by - 116 + (bounce * 0.35), 45, 49, rot=0.38 + tilt, is_far=True)

        # Far arm swinging opposite
        far_arm_dx = {1: -10, 2: 28, 3: 84, 4: 46}[phase]
        far_arm_dy = {1: 68, 2: 64, 3: 24, 4: 46}[phase]
        draw_arm(ctx, bx + 46, by + 16, bx + far_arm_dx, by + far_arm_dy, 19, C_CREAM, C_FUR_DARK, 14)

        # Connected kicking Bluey legs!
        if phase == 1:
            draw_leg_and_foot(ctx, bx + 26, by + 88, bx + 56, BASELINE_Y - 22, -0.24, C_FUR_DARK)
            draw_leg_and_foot(ctx, bx - 26, by + 90, bx - 54, BASELINE_Y - 24, 0.32, C_FUR)
        elif phase == 2:
            draw_leg_and_foot(ctx, bx + 20, by + 88, bx + 24, BASELINE_Y - 16, 0.0, C_FUR_DARK)
            draw_leg_and_foot(ctx, bx - 18, by + 90, bx - 14, BASELINE_Y - 16, 0.04, C_FUR)
        elif phase == 3:
            draw_leg_and_foot(ctx, bx - 22, by + 90, bx - 54, BASELINE_Y - 20, 0.24, C_FUR_DARK)
            draw_leg_and_foot(ctx, bx + 24, by + 88, bx + 58, BASELINE_Y - 26, -0.28, C_FUR)
        else:
            draw_leg_and_foot(ctx, bx + 22, by + 86, bx + 34, BASELINE_Y - 28, -0.18, C_FUR_DARK)
            draw_leg_and_foot(ctx, bx - 22, by + 86, bx - 26, BASELINE_Y - 24, 0.16, C_FUR)

        draw_upright_body(ctx, bx, by, bw=158, bh=224, tilt=tilt)
        draw_ear(ctx, bx - 64, by - 110 + (bounce * 0.45), 54, 58, rot=-0.35 - tilt * 1.4)

        near_arm_dx = {1: 38, 2: -18, 3: -76, 4: -38}[phase]
        near_arm_dy = {1: 42, 2: 68, 3: 44, 4: 60}[phase]
        draw_arm(ctx, bx - 44, by + 20, bx + near_arm_dx, by + near_arm_dy, 21, C_CREAM, C_FUR, 15)

        draw_bluey_eyes(ctx, bx + 24, by - 52, mode="open", pupil_dx=7, pupil_dy=-1, brow_mode="happy")
        draw_snout_and_mouth(ctx, bx + 34, by - 6, mouth_mode="big_laugh" if phase in (1, 3) else "grin")

    elif name in ("listen_1", "listen_2"):
        # Standing tall on tippy-toes, cupping a paw behind a GIANT radar ear + side-eye!
        is_alt = (name == "listen_2")
        bx, by = 248, 272
        tilt = 0.07 if is_alt else -0.05

        draw_tail(ctx, bx - 64, by + 104, "curly")
        draw_ear(ctx, bx + 54, by - 130, 48, 54, rot=0.28, is_far=True)

        # Connected tippy-toe legs!
        draw_leg_and_foot(ctx, bx + 24, by + 104, bx + 26, BASELINE_Y - 18, 0.34, C_FUR_DARK, 23)
        draw_leg_and_foot(ctx, bx - 26, by + 106, bx - 28, BASELINE_Y - 16, 0.30, C_FUR, 24)

        draw_upright_body(ctx, bx, by, bw=148, bh=252, tilt=tilt)

        # GIANT exaggerated cartoon radar ear!
        draw_ear(ctx, bx - 66, by - 124, 64, 70, rot=-0.22 + (0.14 if is_alt else 0.0))

        draw_arm(ctx, bx + 54, by + 12, bx + 68, by + 48, 19, C_CREAM, C_FUR_DARK, 14)
        # Paw cupped behind the giant ear!
        draw_arm(ctx, bx - 54, by + 8, bx - 102, by - 76 + (6 if is_alt else 0), 21, C_CREAM, C_FUR, 16)

        draw_bluey_eyes(
            ctx, bx + 20, by - 64,
            mode="side",
            pupil_dx=(10 if is_alt else -6),
            pupil_dy=-2,
            brow_mode="suspicious" if is_alt else "high_curious",
        )
        draw_snout_and_mouth(ctx, bx + 30, by - 16, mouth_mode="tiny_o" if is_alt else "grin")

    elif name in ("cheese_1", "cheese_2"):
        # Holding an ABSURDLY GIANT wedge of Swiss cheese -> giant chipmunk cheeks!
        is_chew = (name == "cheese_2")
        bx, by = 210, 294

        draw_tail(ctx, bx - 68, by + 90, "curly")
        draw_ear(ctx, bx + 50, by - 118, 46, 50, rot=0.32, is_far=True)
        draw_leg_and_foot(ctx, bx + 30, by + 92, bx + 32, BASELINE_Y - 16, 0.0, C_FUR_DARK)
        draw_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0, C_FUR)

        draw_upright_body(ctx, bx, by, bw=164, bh=232, squash_x=1.04 if is_chew else 1.0)
        draw_ear(ctx, bx - 62, by - 114, 54, 58, rot=-0.30)

        draw_arm(ctx, bx + 60, by + 26, bx + 132, by + 44, 20, C_CREAM, C_FUR_DARK, 15)

        if not is_chew:
            draw_bluey_eyes(ctx, bx + 20, by - 56, mode="open", pupil_dx=8, pupil_dy=4, brow_mode="high_curious")
            draw_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="chomp_open")
            draw_giant_cheese(ctx, bx + 118, by + 34, rot=-0.16, bitten=False, scale=1.06)
        else:
            draw_bluey_eyes(ctx, bx + 20, by - 58, mode="happy_closed", brow_mode="happy")
            draw_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="stuffed_chew", cheek_puff=1.05)
            draw_giant_cheese(ctx, bx + 124, by + 50, rot=-0.06, bitten=True, scale=1.02)
            draw_comic_sparkle(ctx, bx - 36, by - 78, 13, C_SHOCK)
            draw_comic_sparkle(ctx, bx + 86, by - 90, 11, C_SHOCK)

        # Near arm hugs the lower part of the cheese so stuffed cheeks stay 100% visible!
        draw_arm(ctx, bx - 44, by + 34, bx + 72, by + 62, 21, C_CREAM, C_FUR, 16)

    elif name in ("groom_1", "groom_2"):
        # Silly tongue-out concentration grooming with unobstructed goofy face!
        is_ear = (name == "groom_2")
        bx, by = 248, 294
        draw_tail(ctx, bx - 68, by + 90, "curly")
        draw_ear(ctx, bx + 54, by - 118, 46, 50, rot=0.35, is_far=True)
        draw_leg_and_foot(ctx, bx + 32, by + 92, bx + 34, BASELINE_Y - 16, 0.0, C_FUR_DARK)
        draw_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0, C_FUR)

        # Far arm casually on hip in ear-pull pose so it NEVER blocks her funny face!
        if is_ear:
            draw_arm(ctx, bx + 56, by + 18, bx + 98, by + 54, 20, C_CREAM, C_FUR_DARK, 14)

        draw_upright_body(ctx, bx, by, bw=164, bh=232, tilt=(-0.06 if is_ear else 0.04))

        if not is_ear:
            draw_ear(ctx, bx - 62, by - 114, 54, 58, rot=-0.32)
            draw_bluey_eyes(ctx, bx + 18, by - 56, mode="happy_closed", brow_mode="focus")
            draw_snout_and_mouth(ctx, bx + 26, by - 10, mouth_mode="tongue_out")
            # Paws scrubbing cheeks on either side of mouth
            draw_arm(ctx, bx + 58, by + 22, bx + 68, by - 4, 20, C_CREAM, C_FUR_DARK, 15)
            draw_arm(ctx, bx - 52, by + 22, bx - 16, by + 4, 22, C_CREAM, C_FUR, 15)
        else:
            # Pulling her own giant floppy ear down with near paw while making a funny :P face!
            draw_ear(ctx, bx - 74, by - 82, 54, 58, rot=-1.02, folded=True)
            draw_bluey_eyes(ctx, bx + 20, by - 54, mode="squint_focus", pupil_dx=-6, pupil_dy=-2, brow_mode="focus")
            draw_snout_and_mouth(ctx, bx + 28, by - 8, mouth_mode="tongue_out")
            draw_arm(ctx, bx - 52, by + 16, bx - 84, by - 56, 22, C_CREAM, C_FUR, 16)

        for (sx, sy, sr) in ((bx - 114, by - 106, 12), (bx + 98, by - 92, 9)):
            draw_oval(ctx, sx, sy, sr, sr)
            stroke_fill(ctx, C_BUBBLE, lw=3.5, outline=(0.35, 0.58, 0.78, 0.85))
        draw_comic_sparkle(ctx, bx - 102, by - 134, 12, C_WHITE)

    elif name == "yawn":
        bx, by = 248, 286
        draw_tail(ctx, bx - 68, by + 98, "curly")
        draw_ear(ctx, bx + 54, by - 126, 46, 50, rot=0.45, is_far=True)
        draw_arm(ctx, bx + 52, by - 8, bx + 98, by - 138, 20, C_CREAM, C_FUR_DARK, 15)
        draw_leg_and_foot(ctx, bx + 30, by + 98, bx + 32, BASELINE_Y - 16, 0.0, C_FUR_DARK)
        draw_leg_and_foot(ctx, bx - 30, by + 98, bx - 30, BASELINE_Y - 14, 0.0, C_FUR)

        draw_upright_body(ctx, bx, by, bw=154, bh=246, tilt=-0.06, squash_x=0.96, squash_y=1.04)
        draw_ear(ctx, bx - 66, by - 120, 54, 58, rot=-0.48)
        draw_arm(ctx, bx - 50, by - 4, bx - 102, by - 132, 22, C_CREAM, C_FUR, 16)

        draw_bluey_eyes(ctx, bx + 18, by - 64, mode="yawn_squeeze", brow_mode="relaxed")
        draw_snout_and_mouth(ctx, bx + 24, by - 14, mouth_mode="mega_yawn")

    elif name in ("sleep_1", "sleep_2"):
        # Sprawled flat sleeping with connected lazy legs & growing/shrinking nose bubble!
        is_big = (name == "sleep_2")
        bx, by = 226, 386 - (4 if is_big else 0)

        draw_tail(ctx, bx - 104, by + 32, "flat_sleep")
        draw_leg_and_foot(ctx, bx - 88, by + 32, bx - 114, BASELINE_Y - 18, -0.32, C_FUR_DARK, 22)
        draw_leg_and_foot(ctx, bx - 64, by + 36, bx - 76, BASELINE_Y - 15, -0.10, C_FUR, 23)

        ctx.save()
        ctx.translate(bx, by)
        ctx.rotate(math.pi / 2.0 - 0.04)
        draw_upright_body(ctx, 0, 0, bw=136 + (8 if is_big else 0), bh=242)
        ctx.restore()

        draw_ear(ctx, bx + 80, by - 60, 42, 46, rot=0.55, is_far=True, folded=True)
        draw_ear(ctx, bx + 18, by - 66, 50, 54, rot=-0.35, folded=True)

        draw_arm(ctx, bx + 52, by + 40, bx + 106, BASELINE_Y - 18, 20, C_CREAM, C_FUR, 15)

        draw_bluey_eyes(ctx, bx + 78, by - 10, mode="sleep_closed", brow_mode="relaxed", eye_scale=0.92)
        draw_snout_and_mouth(
            ctx, bx + 98, by + 24,
            mouth_mode="sleep_smile",
            nose_bubble=(1.0 if is_big else 0.30),
            whisker_droop=5.0,
            snout_scale=0.95,
        )

    elif name in ("dance_1", "dance_2"):
        # Hilarious Bluey-intro disco/boogie dance poses!
        is_alt = (name == "dance_2")
        bx, by = 248, 286
        tilt = -0.15 if not is_alt else 0.15

        draw_tail(ctx, bx - 68, by + 84, "walk_high" if not is_alt else "up_wiggly")
        draw_ear(ctx, bx + 54, by - 120, 46, 50, rot=0.42 if not is_alt else 0.20, is_far=True)

        if not is_alt:
            # Far arm pointing HIGH disco-style! Near leg kicked playfully forward!
            draw_arm(ctx, bx + 48, by - 4, bx + 124, by - 118, 20, C_CREAM, C_FUR_DARK, 15)
            draw_leg_and_foot(ctx, bx + 20, by + 90, bx + 20, BASELINE_Y - 16, 0.05, C_FUR_DARK)
            draw_leg_and_foot(ctx, bx - 28, by + 88, bx - 84, BASELINE_Y - 46, -0.42, C_FUR)
        else:
            # Opposite groove: far arm grooving down-out, far leg kicked forward!
            draw_arm(ctx, bx + 52, by + 14, bx + 112, by + 56, 20, C_CREAM, C_FUR_DARK, 15)
            draw_leg_and_foot(ctx, bx + 26, by + 88, bx + 84, BASELINE_Y - 46, -0.35, C_FUR_DARK)
            draw_leg_and_foot(ctx, bx - 22, by + 90, bx - 20, BASELINE_Y - 16, -0.05, C_FUR)

        draw_upright_body(ctx, bx, by, bw=158, bh=228, tilt=tilt, squash_x=1.02, squash_y=0.98)
        draw_ear(ctx, bx - 64, by - 114, 54, 58, rot=-0.22 if not is_alt else -0.48)

        if not is_alt:
            # Near arm grooving across belly/hip
            draw_arm(ctx, bx - 48, by + 18, bx + 16, by + 54, 22, C_CREAM, C_FUR, 16)
        else:
            # Near arm pointing HIGH disco-style!
            draw_arm(ctx, bx - 48, by - 2, bx - 122, by - 116, 22, C_CREAM, C_FUR, 16)

        draw_bluey_eyes(
            ctx, bx + (14 if not is_alt else 24), by - 54,
            mode="happy_closed" if is_alt else "open",
            pupil_dx=6, pupil_dy=-4,
            brow_mode="high_curious" if not is_alt else "happy",
        )
        draw_snout_and_mouth(ctx, bx + (22 if not is_alt else 32), by - 8, mouth_mode="big_laugh")

        # Festive little disco sparkles around the dancing paws
        draw_comic_sparkle(ctx, bx + (144 if not is_alt else -142), by - 134, 14, C_SHOCK)
        draw_comic_sparkle(ctx, bx + (-112 if not is_alt else 132), by - 54, 10, C_PINK)

    elif name in ("jump_1", "jump_2"):
        # Pure joy leaping across the screen!
        is_peak = (name == "jump_2")
        bx, by = 248, 252 if is_peak else 274
        tilt = 0.14 if not is_peak else 0.05

        draw_tail(ctx, bx - 72, by + 84, "walk_low" if not is_peak else "walk_high")
        draw_ear(ctx, bx + 54, by - 124, 46, 52, rot=0.52, is_far=True)

        # Far arm flung high in pure joy!
        draw_arm(ctx, bx + 48, by - 2, bx + 124, by - 94 if is_peak else by - 78, 20, C_CREAM, C_FUR_DARK, 15)

        if not is_peak:
            # Takeoff spring pose: back leg pushing off, front knee lifted happily
            draw_leg_and_foot(ctx, bx - 28, by + 90, bx - 68, by + 160, 0.55, C_FUR_DARK)
            draw_leg_and_foot(ctx, bx + 26, by + 86, bx + 68, by + 132, -0.30, C_FUR)
        else:
            # Mid-air ecstatic star-jump: legs joyfully kicked wide/tucked up high!
            draw_leg_and_foot(ctx, bx + 30, by + 86, bx + 84, by + 136, -0.45, C_FUR_DARK)
            draw_leg_and_foot(ctx, bx - 30, by + 86, bx - 84, by + 138, 0.50, C_FUR)

        draw_upright_body(
            ctx, bx, by, bw=156, bh=226, tilt=tilt,
            squash_x=0.95 if not is_peak else 1.03,
            squash_y=1.06 if not is_peak else 0.97,
        )
        draw_ear(ctx, bx - 68, by - 118, 54, 58, rot=-0.55)

        # Near arm raised wide in delight!
        draw_arm(ctx, bx - 48, by + 0, bx - 122, by - 90 if is_peak else by - 66, 22, C_CREAM, C_FUR, 16)

        draw_bluey_eyes(
            ctx, bx + 22, by - 52,
            mode="happy_closed" if is_peak else "open",
            pupil_dx=7, pupil_dy=-4,
            brow_mode="high_curious",
        )
        draw_snout_and_mouth(ctx, bx + 32, by - 6, mouth_mode="big_laugh")

        # Joyful mid-air sparkles!
        draw_comic_sparkle(ctx, bx + 136, by - 112, 13, C_SHOCK)
        draw_comic_sparkle(ctx, bx - 134, by - 104, 11, C_WHITE)

    elif name in ("hacker_1", "hacker_2"):
        # Cool nerd-glasses Hacker mouse furiously typing on a mini-laptop!
        is_alt = (name == "hacker_2")
        bx, by = 204, 300
        draw_tail(ctx, bx - 68, by + 84, "curly")
        draw_ear(ctx, bx + 52, by - 118, 46, 50, rot=0.35, is_far=True)
        draw_leg_and_foot(ctx, bx + 28, by + 88, bx + 32, BASELINE_Y - 16, 0.0, C_FUR_DARK)
        draw_leg_and_foot(ctx, bx - 28, by + 90, bx - 28, BASELINE_Y - 14, 0.0, C_FUR)

        draw_upright_body(ctx, bx, by, bw=160, bh=228, tilt=0.07)
        draw_ear(ctx, bx - 60, by - 114, 54, 58, rot=-0.30)

        # Far typing arm alternating up/down over laptop keyboard
        draw_arm(ctx, bx + 52, by + 18, bx + 124, by + (64 if not is_alt else 46), 19, C_CREAM, C_FUR_DARK, 14)

        draw_bluey_eyes(ctx, bx + 24, by - 54, mode="open", pupil_dx=8, pupil_dy=4, brow_mode="happy")
        draw_nerd_glasses(ctx, bx + 24, by - 52)
        draw_snout_and_mouth(ctx, bx + 32, by - 8, mouth_mode="grin" if not is_alt else "tongue_out")

        # Mini-laptop sitting in front of the mouse
        draw_mini_laptop(ctx, bx + 144, by + 68, screen_glow=is_alt)

        # Near typing arm alternating opposite to far arm
        draw_arm(ctx, bx - 44, by + 22, bx + 98, by + (50 if not is_alt else 70), 21, C_CREAM, C_FUR, 15)

    elif name in ("chase_1", "chase_2"):
        # Excitedly bounding & reaching UPWARD chasing a fluttering butterfly!
        is_hop = (name == "chase_2")
        bx, by = 248, 266 if is_hop else 284
        tilt = 0.14 if not is_hop else 0.08

        draw_tail(ctx, bx - 70, by + 84, "walk_high")
        draw_ear(ctx, bx + 56, by - 120, 46, 50, rot=0.45, is_far=True)
        # Far paw reaching eagerly UP toward the sky!
        draw_arm(ctx, bx + 48, by - 4, bx + 126, by - (112 if is_hop else 86), 20, C_CREAM, C_FUR_DARK, 15)

        if not is_hop:
            draw_leg_and_foot(ctx, bx + 26, by + 88, bx + 62, BASELINE_Y - 22, -0.28, C_FUR_DARK)
            draw_leg_and_foot(ctx, bx - 26, by + 90, bx - 58, BASELINE_Y - 26, 0.36, C_FUR)
        else:
            draw_leg_and_foot(ctx, bx + 26, by + 86, bx + 64, by + 148, -0.35, C_FUR_DARK)
            draw_leg_and_foot(ctx, bx - 26, by + 88, bx - 64, by + 154, 0.44, C_FUR)

        draw_upright_body(ctx, bx, by, bw=156, bh=224, tilt=tilt, squash_x=0.97, squash_y=1.04)
        draw_ear(ctx, bx - 66, by - 114, 54, 58, rot=-0.42)
        draw_arm(ctx, bx - 44, by + 6, bx + 84, by - (98 if is_hop else 62), 22, C_CREAM, C_FUR, 16)

        draw_bluey_eyes(ctx, bx + 24, by - 54, mode="open", pupil_dx=8, pupil_dy=-9, brow_mode="high_curious")
        draw_snout_and_mouth(ctx, bx + 34, by - 8, mouth_mode="big_laugh")

    elif name in ("knock_1", "knock_2"):
        # Knocking curiously on the screen glass -> friendly enthusiastic wave!
        is_wave = (name == "knock_2")
        bx, by = 248, 294

        draw_tail(ctx, bx - 68, by + 90, "curly")
        draw_ear(ctx, bx + 54, by - 118, 46, 50, rot=0.32, is_far=True)
        draw_arm(ctx, bx + 56, by + 18, bx + 98, by + 56, 20, C_CREAM, C_FUR_DARK, 14)
        draw_leg_and_foot(ctx, bx + 32, by + 92, bx + 34, BASELINE_Y - 16, 0.0, C_FUR_DARK)
        draw_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0, C_FUR)

        draw_upright_body(ctx, bx, by, bw=164, bh=232, tilt=(0.04 if not is_wave else -0.05))
        draw_ear(ctx, bx - 62, by - 114, 54, 58, rot=-0.30)

        if not is_wave:
            # Leaning in curiously, big near paw tapping right on the screen glass!
            draw_bluey_eyes(ctx, bx + 20, by - 56, mode="open", pupil_dx=2, pupil_dy=0, brow_mode="high_curious")
            draw_snout_and_mouth(ctx, bx + 26, by - 10, mouth_mode="tiny_o")
            draw_arm(ctx, bx - 48, by + 20, bx + 62, by + 20, 23, C_CREAM, C_FUR, 19)
            draw_comic_sparkle(ctx, bx + 90, by + 14, 13, C_SHOCK)
        else:
            # Big happy grin & joyful high wave!
            draw_bluey_eyes(ctx, bx + 20, by - 56, mode="happy_closed", brow_mode="happy")
            draw_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="big_laugh")
            draw_arm(ctx, bx - 48, by + 10, bx - 122, by - 96, 22, C_CREAM, C_FUR, 17)
            # Cute wave motion arcs next to waving paw
            ctx.set_line_width(4.5)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            set_rgba(ctx, C_OUTLINE)
            ctx.new_path()
            ctx.arc(bx - 124, by - 98, 28, math.pi * 0.95, math.pi * 1.48)
            ctx.stroke()

    elif name == "roll_1":
        # Tucked-up cute cartoon somersault ball centered cleanly for 360° QML spin!
        cx, cy = 256, 300
        # Curly tail wrapped around outside of ball
        ctx.save()
        ctx.new_path()
        ctx.arc(cx, cy, 118, math.pi * 0.55, math.pi * 1.35)
        set_rgba(ctx, C_OUTLINE)
        ctx.set_line_width(22.0)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke_preserve()
        set_rgba(ctx, C_PINK)
        ctx.set_line_width(10.5)
        ctx.stroke()
        ctx.restore()

        # Round rolling cartoon ball body
        draw_oval(ctx, cx, cy, 108, 104)
        stroke_fill(ctx, C_FUR, lw=8.0)

        # Clipped Bluey patches & tummy swirl inside ball
        ctx.save()
        draw_oval(ctx, cx, cy, 104, 100)
        ctx.clip()
        draw_oval(ctx, cx - 42, cy - 42, 54, 48)
        set_rgba(ctx, C_FUR_DARK)
        ctx.fill()
        draw_oval(ctx, cx + 22, cy + 32, 66, 56)
        set_rgba(ctx, C_CREAM)
        ctx.fill()
        ctx.restore()

        # Tucked ears hugging the ball
        draw_ear(ctx, cx - 56, cy - 72, 42, 44, rot=-0.55, folded=True)
        draw_ear(ctx, cx + 44, cy - 78, 38, 40, rot=0.55, is_far=True, folded=True)
        # Cute squeezed tumbling face & tucked paws!
        draw_bluey_eyes(ctx, cx + 12, cy - 16, mode="yawn_squeeze", brow_mode="happy", eye_scale=0.86)
        draw_snout_and_mouth(ctx, cx + 24, cy + 20, mouth_mode="tiny_o", snout_scale=0.88)
        draw_oval(ctx, cx - 34, cy + 44, 18, 15)
        stroke_fill(ctx, C_CREAM, lw=6.0)
        draw_oval(ctx, cx + 56, cy + 50, 18, 15)
        stroke_fill(ctx, C_CREAM, lw=6.0)

    elif name == "roll_2":
        # Sheepish dizzy grin right after landing the 360° somersault!
        bx, by = 248, 298
        draw_tail(ctx, bx - 68, by + 88, "curly")
        draw_ear(ctx, bx + 56, by - 114, 46, 50, rot=0.52, is_far=True, folded=True)
        draw_arm(ctx, bx + 54, by + 20, bx + 104, by + 44, 20, C_CREAM, C_FUR_DARK, 14)
        draw_leg_and_foot(ctx, bx + 34, by + 90, bx + 44, BASELINE_Y - 16, 0.14, C_FUR_DARK)
        draw_leg_and_foot(ctx, bx - 32, by + 92, bx - 38, BASELINE_Y - 14, -0.14, C_FUR)

        draw_upright_body(ctx, bx, by, bw=164, bh=228, tilt=0.07)
        draw_ear(ctx, bx - 64, by - 110, 54, 58, rot=-0.52, folded=True)
        # Near paw rubbing head bashfully
        draw_arm(ctx, bx - 50, by + 16, bx - 74, by - 78, 21, C_CREAM, C_FUR, 15)

        draw_bluey_eyes(ctx, bx + 20, by - 52, mode="dizzy", brow_mode="high_curious")
        draw_snout_and_mouth(ctx, bx + 28, by - 6, mouth_mode="grin")

    elif name in ("bubbles_1", "bubbles_2"):
        # Blowing soap bubbles with puffed cheeks -> gazing up in delight!
        is_watch = (name == "bubbles_2")
        bx, by = 228, 294

        draw_tail(ctx, bx - 68, by + 90, "curly")
        draw_ear(ctx, bx + 54, by - 118, 46, 50, rot=0.35, is_far=True)
        draw_arm(ctx, bx + 54, by + 20, bx + 94, by + 56, 20, C_CREAM, C_FUR_DARK, 14)
        draw_leg_and_foot(ctx, bx + 32, by + 92, bx + 34, BASELINE_Y - 16, 0.0, C_FUR_DARK)
        draw_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0, C_FUR)

        draw_upright_body(ctx, bx, by, bw=164, bh=232, tilt=(-0.05 if is_watch else 0.03))
        draw_ear(ctx, bx - 62, by - 114, 54, 58, rot=-0.32)

        # Bubble wand held in near paw!
        wx, wy = (bx + 104, by + 18) if is_watch else (bx + 114, by - 10)
        draw_arm(ctx, bx - 44, by + 22, wx - 22, wy + 28, 21, C_CREAM, C_FUR, 15)
        ctx.save()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path()
        ctx.move_to(wx - 22, wy + 28)
        ctx.line_to(wx + 6, wy - 8)
        set_rgba(ctx, C_OUTLINE)
        ctx.set_line_width(10.0)
        ctx.stroke_preserve()
        set_rgba(ctx, C_CHEESE)
        ctx.set_line_width(4.5)
        ctx.stroke()
        draw_oval(ctx, wx + 14, wy - 20, 14, 18, rot=0.25)
        stroke_fill(ctx, C_BUBBLE, lw=4.8)
        ctx.restore()

        if not is_watch:
            draw_bluey_eyes(ctx, bx + 20, by - 56, mode="open", pupil_dx=8, pupil_dy=1, brow_mode="happy")
            draw_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="tiny_o", cheek_puff=0.72)
        else:
            draw_bluey_eyes(ctx, bx + 20, by - 58, mode="open", pupil_dx=6, pupil_dy=-9, brow_mode="high_curious")
            draw_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="grin")

    elif name in ("coffee_1", "coffee_2"):
        # Cozy sipping mini coffee mug -> GIGANTIC wide-awake caffeine eyes!
        is_buzz = (name == "coffee_2")
        bx, by = 236, 294

        draw_tail(ctx, bx - 68, by + 90, "up_wiggly" if is_buzz else "curly")
        draw_ear(ctx, bx + 54, by - 118, 46, 50, rot=(0.24 if is_buzz else 0.36), is_far=True)
        draw_leg_and_foot(ctx, bx + 32, by + 92, bx + 34, BASELINE_Y - 16, 0.0, C_FUR_DARK)
        draw_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0, C_FUR)

        draw_upright_body(ctx, bx, by, bw=164, bh=232, squash_x=(0.98 if is_buzz else 1.0), squash_y=(1.03 if is_buzz else 1.0))
        draw_ear(ctx, bx - 62, by - 114, 54, 58, rot=(-0.22 if is_buzz else -0.34))

        if not is_buzz:
            draw_arm(ctx, bx + 56, by + 20, bx + 98, by + 32, 20, C_CREAM, C_FUR_DARK, 14)
            draw_bluey_eyes(ctx, bx + 20, by - 56, mode="happy_closed", brow_mode="relaxed")
            draw_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="sleep_smile")
            draw_coffee_mug(ctx, bx + 78, by + 30, rot=-0.08)
            draw_arm(ctx, bx - 44, by + 24, bx + 56, by + 38, 21, C_CREAM, C_FUR, 15)
        else:
            # WIDE AWAKE CAFFEINE ENERGY!!
            draw_arm(ctx, bx + 56, by + 16, bx + 114, by - 22, 20, C_CREAM, C_FUR_DARK, 14)
            draw_coffee_mug(ctx, bx + 124, by - 36, rot=0.18)
            draw_bluey_eyes(ctx, bx + 20, by - 56, mode="wide", pupil_dx=4, pupil_dy=0, brow_mode="shock", eye_scale=1.08)
            draw_snout_and_mouth(ctx, bx + 28, by - 6, mouth_mode="big_laugh")
            draw_arm(ctx, bx - 48, by + 14, bx - 106, by - 44, 21, C_CREAM, C_FUR, 15)
            draw_comic_sparkle(ctx, bx - 118, by - 88, 13, C_SHOCK)
            draw_comic_sparkle(ctx, bx + 102, by - 112, 11, C_SHOCK)

    elif name in ("jetpack_1", "jetpack_2"):
        # Superhero Jetpack flight pose soaring aerodynamically across the screen!
        big_flame = (name == "jetpack_2")
        bx, by = 264, 266

        ctx.save()
        ctx.translate(bx, by)
        ctx.rotate(0.62)

        # Twin-nozzle cartoon jetpack strapped neatly on her back!
        draw_jetpack(ctx, -84, 16, rot=0.18, big_flame=big_flame)
        draw_tail(ctx, -64, 96, "walk_low")
        draw_ear(ctx, 50, -116, 44, 48, rot=0.38, is_far=True)
        # Superhero far arm stretched forward!
        draw_arm(ctx, 48, -14, 116, -98, 19, C_CREAM, C_FUR_DARK, 15)
        # Trailing superhero legs
        draw_leg_and_foot(ctx, 22, 92, 14, 154, 0.65, C_FUR_DARK)
        draw_leg_and_foot(ctx, -24, 92, -36, 156, 0.72, C_FUR)

        draw_upright_body(ctx, 0, 0, bw=154, bh=222)
        draw_ear(ctx, -58, -112, 52, 56, rot=-0.42)
        # Near superhero arm stretched forward!
        draw_arm(ctx, -40, -10, 62, -106, 21, C_CREAM, C_FUR, 16)

        draw_bluey_eyes(ctx, 20, -54, mode="open", pupil_dx=6, pupil_dy=-4, brow_mode="high_curious")
        # Cool aviator goggles perched on forehead
        draw_nerd_glasses(ctx, 18, -86)
        draw_snout_and_mouth(ctx, 28, -8, mouth_mode="big_laugh")
        ctx.restore()

    elif name in ("juggle_1", "juggle_2"):
        # Proudly juggling 3 mini cheese cubes (balls animated live in ExtraSceneOverlay)!
        is_alt = (name == "juggle_2")
        bx, by = 248, 294

        draw_tail(ctx, bx - 68, by + 90, "curly")
        draw_ear(ctx, bx + 54, by - 118, 46, 50, rot=0.34, is_far=True)
        draw_leg_and_foot(ctx, bx + 32, by + 92, bx + 34, BASELINE_Y - 16, 0.0, C_FUR_DARK)
        draw_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0, C_FUR)

        # Far arm alternating high toss / low catch
        draw_arm(ctx, bx + 54, by + 12, bx + 114, by + (-44 if not is_alt else 24), 20, C_CREAM, C_FUR_DARK, 15)

        draw_upright_body(ctx, bx, by, bw=162, bh=230, tilt=(-0.04 if not is_alt else 0.04))
        draw_ear(ctx, bx - 62, by - 114, 54, 58, rot=-0.32)

        # Near arm alternating opposite to far arm
        draw_arm(ctx, bx - 50, by + 14, bx - 112, by + (24 if not is_alt else -44), 22, C_CREAM, C_FUR, 16)

        draw_bluey_eyes(ctx, bx + 20, by - 56, mode="open", pupil_dx=(4 if not is_alt else -3), pupil_dy=-9, brow_mode="high_curious")
        draw_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="grin")

    elif name == "startle":
        # PEAK CARTOON SHOCK — launched mid-air with connected splayed legs & bug eyes!
        bx, by = 250, 250

        ctx.set_line_width(6.5)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        set_rgba(ctx, C_SHOCK)
        for angle in (-2.55, -2.05, -1.05, -0.45, 0.15):
            x1 = bx + math.cos(angle) * 144
            y1 = by - 22 + math.sin(angle) * 144
            x2 = bx + math.cos(angle) * 184
            y2 = by - 22 + math.sin(angle) * 184
            ctx.move_to(x1, y1)
            ctx.line_to(x2, y2)
        ctx.stroke()

        draw_tail(ctx, bx - 72, by + 84, "shock")
        draw_ear(ctx, bx + 64, by - 128, 46, 52, rot=0.68, is_far=True)

        # Connected wildly splayed mid-air legs & arms!
        draw_arm(ctx, bx + 54, by + 4, bx + 132, by - 60, 20, C_CREAM, C_FUR_DARK, 15)
        draw_leg_and_foot(ctx, bx + 32, by + 88, bx + 72, by + 150, 0.48, C_FUR_DARK, 23)
        draw_leg_and_foot(ctx, bx - 32, by + 88, bx - 74, by + 150, -0.48, C_FUR, 24)

        draw_upright_body(ctx, bx, by, bw=154, bh=228, squash_x=0.95, squash_y=1.05)
        draw_ear(ctx, bx - 72, by - 122, 54, 60, rot=-0.72)

        draw_arm(ctx, bx - 54, by + 4, bx - 130, by - 56, 22, C_CREAM, C_FUR, 16)

        draw_bluey_eyes(ctx, bx + 18, by - 50, mode="wide", pupil_dx=2, pupil_dy=0, brow_mode="shock")
        draw_snout_and_mouth(ctx, bx + 26, by + 2, mouth_mode="shock_o")

    else:
        raise ValueError(f"Unknown sprite name: {name}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    surface.write_to_png(str(out_path))


ALL_SPRITES = [
    "idle_open", "idle_blink",
    "sniff_1", "sniff_2",
    "walk_1", "walk_2", "walk_3", "walk_4",
    "listen_1", "listen_2",
    "cheese_1", "cheese_2",
    "groom_1", "groom_2",
    "yawn", "sleep_1", "sleep_2",
    "dance_1", "dance_2",
    "jump_1", "jump_2",
    "hacker_1", "hacker_2",
    "chase_1", "chase_2",
    "knock_1", "knock_2",
    "roll_1", "roll_2",
    "bubbles_1", "bubbles_2",
    "coffee_1", "coffee_2",
    "jetpack_1", "jetpack_2",
    "juggle_1", "juggle_2",
    "startle",
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--sheet", type=Path, default=None)
    args = parser.parse_args()

    generated = []
    for name in ALL_SPRITES:
        dst = args.output_dir / f"{name}.png"
        render_pose(name, dst)
        generated.append(dst)
        print(f"Rendered Bluey-style sprite: {dst.name}")

    if args.sheet:
        sys.path.insert(0, str(Path(__file__).parent))
        from process_sprites import build_contact_sheet
        build_contact_sheet(generated, args.sheet)
        print(f"Contact sheet saved to {args.sheet}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
