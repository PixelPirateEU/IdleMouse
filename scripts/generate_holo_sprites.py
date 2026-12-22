#!/usr/bin/env python3
"""Generates 22 volumetric sci-fi 'HoloHUD' hologram mouse sprites at 512x512
native RGBA transparency using PyCairo.

Matched directly to the user's installed HoloHUD KDE Plasma 6 theme:
- Primary Neon Cyan:      #00F0FF
- Electric Blue Mesh:     #38B6FF
- Ice Core Wireframe:     #E0FAFF / #7CFFFF
- Translucent Holo Glass: #0B1E38 / #0E4A6E
- Holo Gold (Cheese):     #FFB000
- Holo Emerald (Joy):     #00FF9C
- Holo Violet (Glitch):   #9E7BFF
- Holo Crimson (Alert):   #FF3366
"""

import argparse
import math
import sys
from pathlib import Path
import cairo

SIZE = 512
BASELINE_Y = 468

# --- Exact HoloHUD Palette ---
H_CYAN = (0.0, 0.941, 1.0)         # #00F0FF
H_BLUE = (0.220, 0.714, 1.0)       # #38B6FF
H_ICE = (0.878, 0.980, 1.0)        # #E0FAFF
H_BRIGHT = (0.486, 1.0, 1.0)       # #7CFFFF
H_DEEP = (0.043, 0.145, 0.275)     # #0B2546
H_MID = (0.055, 0.300, 0.480)      # #0E4D7A
H_GOLD = (1.0, 0.690, 0.0)         # #FFB000
H_GOLD_ICE = (1.0, 0.930, 0.620)
H_GREEN = (0.0, 1.0, 0.612)        # #00FF9C
H_VIOLET = (0.620, 0.482, 1.0)     # #9E7BFF
H_ALERT = (1.0, 0.200, 0.400)      # #FF3366
H_ALERT_ICE = (1.0, 0.780, 0.850)


def rgba(rgb, a=1.0):
    return (rgb[0], rgb[1], rgb[2], a)


def draw_oval_path(ctx, cx, cy, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, math.tau)
    ctx.restore()


def draw_rounded_rect_path(ctx, x, y, w, h, r):
    r = min(r, w / 2.0, h / 2.0)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def holo_stroke(ctx, primary=H_CYAN, core=H_ICE, width=3.2, glow_alpha=1.0, preserve=False):
    """Multi-pass volumetric neon hologram rim glow."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)

    # Outer soft bloom
    ctx.set_source_rgba(*rgba(primary, 0.16 * glow_alpha))
    ctx.set_line_width(width * 4.4)
    ctx.stroke_preserve()

    # Mid neon halo
    ctx.set_source_rgba(*rgba(primary, 0.42 * glow_alpha))
    ctx.set_line_width(width * 2.1)
    ctx.stroke_preserve()

    # Crisp luminous wire core
    ctx.set_source_rgba(*rgba(core, 0.96 * glow_alpha))
    ctx.set_line_width(width)
    if preserve:
        ctx.stroke_preserve()
    else:
        ctx.stroke()


def holo_fill_and_glow(ctx, primary=H_CYAN, secondary=H_BLUE, core=H_ICE,
                       glass_alpha=0.40, lw=3.2, with_mesh=True, with_scanlines=True,
                       alert=False):
    """Fill current closed path as a translucent HoloHUD volumetric shell with
    internal radial bloom, hex-mesh, horizontal scanlines, and luminous neon rim."""
    if alert:
        primary = H_ALERT
        secondary = H_VIOLET
        core = H_ALERT_ICE

    # Save path so we can clip & stroke cleanly
    path = ctx.copy_path()

    # 1. Translucent holo-glass interior fill
    ctx.save()
    ctx.clip()

    # Base translucent deep cyan-glass wash
    base_col = (0.28, 0.04, 0.12) if alert else H_DEEP
    ctx.set_source_rgba(*rgba(base_col, glass_alpha))
    ctx.paint()

    # Soft inner volumetric luminescence
    x1, y1, x2, y2 = ctx.clip_extents()
    cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    rad = max(20.0, max(x2 - x1, y2 - y1) * 0.65)
    grad = cairo.RadialGradient(cx + rad * 0.12, cy - rad * 0.15, rad * 0.05, cx, cy, rad)
    grad.add_color_stop_rgba(0.0, *rgba(primary, 0.34))
    grad.add_color_stop_rgba(0.55, *rgba(secondary, 0.18))
    grad.add_color_stop_rgba(1.0, *rgba(primary, 0.42))
    ctx.set_source(grad)
    ctx.paint()

    # 2. Clipped HoloHUD hexagonal wireframe mesh
    if with_mesh:
        ctx.set_line_width(0.95)
        ctx.set_source_rgba(*rgba(secondary, 0.28))
        hex_r = 15.0
        dx = hex_r * 1.5
        dy = hex_r * math.sqrt(3)
        start_x = int(x1 // dx) * dx - dx
        start_y = int(y1 // dy) * dy - dy
        row = 0
        yy = start_y
        while yy <= y2 + dy:
            xx = start_x + (0 if row % 2 == 0 else dx * 0.5)
            while xx <= x2 + dx:
                ctx.new_path()
                for k in range(6):
                    ang = k * math.pi / 3.0
                    px = xx + math.cos(ang) * hex_r * 0.94
                    py = yy + math.sin(ang) * hex_r * 0.94
                    if k == 0:
                        ctx.move_to(px, py)
                    else:
                        ctx.line_to(px, py)
                ctx.close_path()
                ctx.stroke()
                xx += dx * 2.0
            yy += dy * 0.5
            row += 1

    # 3. Clipped crisp horizontal hologram scanlines
    if with_scanlines:
        ctx.set_line_width(1.2)
        y_scan = math.floor(y1 / 6.0) * 6.0
        while y_scan <= y2:
            alpha = 0.24 if int(y_scan) % 18 == 0 else 0.11
            ctx.set_source_rgba(*rgba(core, alpha))
            ctx.move_to(x1, y_scan)
            ctx.line_to(x2, y_scan)
            ctx.stroke()
            y_scan += 6.0

    ctx.restore()

    # 4. Subtle chromatic aberration ghost offset (signature sci-fi hologram vibe)
    ctx.save()
    ctx.translate(2.5 if not alert else 4.5, -1.0)
    ctx.new_path()
    ctx.append_path(path)
    ctx.set_line_width(lw * 0.9)
    ctx.set_source_rgba(*rgba(H_VIOLET if not alert else H_CYAN, 0.35 if not alert else 0.55))
    ctx.stroke()
    ctx.restore()

    # 5. Luminous multi-pass neon outline
    ctx.new_path()
    ctx.append_path(path)
    holo_stroke(ctx, primary=primary, core=core, width=lw)


def draw_emitter_pad(ctx, cx, cy=BASELINE_Y + 4, rx=108.0, ry=20.0, alert=False, dim=False):
    """Draw the glowing HoloHUD floor projection ring & faint upward light beam."""
    primary = H_ALERT if alert else H_CYAN
    secondary = H_VIOLET if alert else H_BLUE
    alpha_mul = 0.65 if dim else 1.0

    ctx.save()
    # Soft floor glow bloom
    grad = cairo.RadialGradient(cx, cy, 4, cx, cy, rx * 1.2)
    grad.add_color_stop_rgba(0.0, *rgba(primary, 0.30 * alpha_mul))
    grad.add_color_stop_rgba(0.55, *rgba(secondary, 0.12 * alpha_mul))
    grad.add_color_stop_rgba(1.0, *rgba(primary, 0.0))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1.0, ry / rx * 1.3)
    ctx.arc(0, 0, rx * 1.2, 0, math.tau)
    ctx.restore()
    ctx.set_source(grad)
    ctx.fill()

    # Faint upward volumetric projector cone
    beam = cairo.LinearGradient(cx, cy, cx, cy - 165)
    beam.add_color_stop_rgba(0.0, *rgba(primary, 0.16 * alpha_mul))
    beam.add_color_stop_rgba(0.6, *rgba(secondary, 0.05 * alpha_mul))
    beam.add_color_stop_rgba(1.0, *rgba(primary, 0.0))
    ctx.new_path()
    ctx.move_to(cx - rx * 0.72, cy)
    ctx.line_to(cx - rx * 1.15, cy - 165)
    ctx.line_to(cx + rx * 1.15, cy - 165)
    ctx.line_to(cx + rx * 0.72, cy)
    ctx.close_path()
    ctx.set_source(beam)
    ctx.fill()

    # Outer dashed HUD ring
    ctx.save()
    ctx.set_dash([14, 9])
    draw_oval_path(ctx, cx, cy, rx, ry)
    holo_stroke(ctx, primary=primary, core=H_ICE if not alert else H_ALERT_ICE, width=1.8, glow_alpha=0.8 * alpha_mul)
    ctx.restore()

    # Inner crisp solid emitter ring
    draw_oval_path(ctx, cx, cy, rx * 0.64, ry * 0.62)
    holo_stroke(ctx, primary=primary, core=H_ICE if not alert else H_ALERT_ICE, width=2.2, glow_alpha=0.95 * alpha_mul)
    ctx.restore()


def draw_holo_tail(ctx, x0, y0, style="curly", alert=False):
    primary = H_ALERT if alert else H_CYAN
    core = H_ALERT_ICE if alert else H_ICE
    ctx.save()
    ctx.new_path()
    ctx.move_to(x0, y0)
    if style == "curly":
        ctx.curve_to(x0 - 52, y0 + 22, x0 - 98, y0 - 22, x0 - 68, y0 - 52)
        ctx.curve_to(x0 - 48, y0 - 70, x0 - 28, y0 - 46, x0 - 48, y0 - 36)
    elif style == "up":
        ctx.curve_to(x0 - 30, y0 - 36, x0 - 8, y0 - 90, x0 - 48, y0 - 116)
        ctx.curve_to(x0 - 68, y0 - 130, x0 - 80, y0 - 102, x0 - 58, y0 - 92)
    elif style == "walk_high":
        ctx.curve_to(x0 - 55, y0 - 8, x0 - 96, y0 - 46, x0 - 80, y0 - 72)
    elif style == "walk_low":
        ctx.curve_to(x0 - 58, y0 + 20, x0 - 96, y0 - 4, x0 - 82, y0 - 26)
    elif style == "sleep":
        ctx.curve_to(x0 - 46, y0 + 14, x0 - 92, y0 + 14, x0 - 108, y0 - 10)
        ctx.curve_to(x0 - 114, y0 - 24, x0 - 90, y0 - 28, x0 - 86, y0 - 10)
    elif style == "shock":
        ctx.curve_to(x0 - 42, y0 - 18, x0 - 84, y0 - 30, x0 - 110, y0 - 12)

    holo_stroke(ctx, primary=primary, core=core, width=4.2)

    # Glowing energy node tip on tail
    pt = ctx.get_current_point()
    # End coordinates handled by glowing pulse bead at base/mid
    ctx.restore()


def draw_holo_ear(ctx, cx, cy, rx, ry, rot=0.0, is_far=False, folded=False, alert=False, radar=False):
    primary = H_ALERT if alert else H_CYAN
    core = H_ALERT_ICE if alert else H_ICE
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    if folded:
        ctx.scale(1.0, 0.72)

    draw_oval_path(ctx, 0, 0, rx, ry)
    holo_fill_and_glow(
        ctx,
        glass_alpha=0.26 if is_far else 0.38,
        lw=2.6 if is_far else 3.2,
        with_mesh=not is_far,
        alert=alert,
    )

    # Inner glowing HUD ear ring
    draw_oval_path(ctx, 4 if not is_far else -2, 3, rx * 0.62, ry * 0.64)
    holo_stroke(ctx, primary=primary, core=H_BRIGHT if not alert else H_ALERT_ICE, width=1.9, glow_alpha=0.82)

    # Extra HUD concentric sensor arc inside ear (stronger when listening!)
    ctx.save()
    ctx.set_dash([6, 5])
    draw_oval_path(ctx, 4 if not is_far else -2, 3, rx * 0.36, ry * 0.38)
    holo_stroke(ctx, primary=H_GREEN if radar else primary, core=core, width=1.4, glow_alpha=0.9 if radar else 0.55)
    ctx.restore()
    ctx.restore()


def draw_holo_arm(ctx, x1, y1, x2, y2, thickness=19.0, alert=False, is_far=False):
    primary = H_ALERT if alert else H_CYAN
    core = H_ALERT_ICE if alert else H_ICE
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path()
    ctx.move_to(x1, y1)
    ctx.line_to(x2, y2)
    ctx.set_source_rgba(*rgba(H_DEEP if not alert else (0.3, 0.05, 0.12), 0.36))
    ctx.set_line_width(thickness)
    ctx.stroke_preserve()
    holo_stroke(ctx, primary=primary, core=core, width=2.4 if is_far else 3.0, glow_alpha=0.72 if is_far else 0.95)

    draw_oval_path(ctx, x2, y2, 13, 11)
    holo_fill_and_glow(ctx, glass_alpha=0.35, lw=2.6, with_mesh=False, with_scanlines=False, alert=alert)
    ctx.restore()


def draw_holo_leg_and_foot(ctx, hip_x, hip_y, foot_x, foot_y, foot_rot=0.0, alert=False, is_far=False):
    primary = H_ALERT if alert else H_CYAN
    core = H_ALERT_ICE if alert else H_ICE
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path()
    ctx.move_to(hip_x, hip_y)
    ctx.line_to(foot_x, foot_y - 4)
    holo_stroke(ctx, primary=primary, core=core, width=2.8 if not is_far else 2.2, glow_alpha=0.75 if is_far else 0.95)

    ctx.translate(foot_x, foot_y)
    ctx.rotate(foot_rot)
    draw_oval_path(ctx, 10, 0, 26, 13)
    holo_fill_and_glow(ctx, glass_alpha=0.36, lw=2.6, with_mesh=False, with_scanlines=False, alert=alert)
    ctx.restore()


def draw_holo_body(ctx, cx, cy, bw=158, bh=228, tilt=0.0, squash_x=1.0, squash_y=1.0, alert=False):
    primary = H_ALERT if alert else H_CYAN
    core = H_ALERT_ICE if alert else H_ICE
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(tilt)
    ctx.scale(squash_x, squash_y)

    # Sleek rounded sci-fi mascot mouse body
    draw_rounded_rect_path(ctx, -bw / 2, -bh / 2, bw, bh, 74)
    holo_fill_and_glow(ctx, glass_alpha=0.42, lw=3.6, with_mesh=True, with_scanlines=True, alert=alert)

    # Subtle glowing inner energy-core tummy ring (adds holographic depth!)
    draw_oval_path(ctx, 16, 48, 44, 54)
    holo_stroke(ctx, primary=primary, core=core, width=1.6, glow_alpha=0.55)

    # Tiny glowing HUD chest status bar / core emblem
    draw_oval_path(ctx, 16, 36, 12, 12)
    holo_stroke(ctx, primary=H_GREEN if not alert else H_ALERT, core=core, width=1.8, glow_alpha=0.85)
    ctx.restore()


def draw_holo_eyes(ctx, cx, cy, mode="open", pupil_dx=4.0, pupil_dy=0.0,
                   brow_mode="happy", eye_scale=1.0, alert=False):
    primary = H_ALERT if alert else H_CYAN
    core = H_ALERT_ICE if alert else H_ICE
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(eye_scale, eye_scale)

    e_left = (-20, 0, 20, 25)
    e_right = (18, -2, 17, 23)

    if mode in ("open", "wide", "side", "squint_focus", "dizzy"):
        for idx, (ex, ey, rx, ry) in enumerate((e_right, e_left)):
            if mode == "wide":
                rx *= 1.18
                ry *= 1.22
            elif mode == "squint_focus":
                ry *= 0.70

            draw_oval_path(ctx, ex, ey, rx, ry)
            ctx.set_source_rgba(*rgba(primary, 0.24))
            ctx.fill_preserve()
            holo_stroke(ctx, primary=primary, core=core, width=2.8)

            # Luminous holographic iris/pupil
            prx = 4.6 if mode == "wide" else 8.5
            pry = 5.6 if mode == "wide" else 11.5
            px = ex + (pupil_dx if mode != "dizzy" else (6 if idx == 0 else -5))
            py = ey + (pupil_dy if mode != "dizzy" else (-7 if idx == 0 else 7))
            draw_oval_path(ctx, px, py, prx, pry)
            ctx.set_source_rgba(*rgba(core, 0.96))
            ctx.fill_preserve()
            holo_stroke(ctx, primary=primary, core=core, width=1.6)

            # Inner HUD ring glint
            draw_oval_path(ctx, px - 2.2, py - 3.5, 2.8, 3.2)
            ctx.set_source_rgba(1.0, 1.0, 1.0, 0.98)
            ctx.fill()

    elif mode == "happy_closed":
        for (ex, ey) in ((-20, 2), (18, 0)):
            ctx.new_path()
            ctx.arc(ex, ey + 7, 15, math.pi * 1.15, math.pi * 1.85)
            holo_stroke(ctx, primary=H_GREEN if not alert else primary, core=core, width=3.4)

    elif mode == "sleep_closed":
        for (ex, ey) in ((-18, 2), (18, 2)):
            ctx.new_path()
            ctx.arc(ex, ey - 4, 14, math.pi * 0.15, math.pi * 0.85)
            holo_stroke(ctx, primary=primary, core=core, width=3.0, glow_alpha=0.8)

    elif mode == "yawn_squeeze":
        ctx.new_path()
        ctx.move_to(-32, -9)
        ctx.line_to(-12, 1)
        ctx.line_to(-32, 11)
        ctx.move_to(30, -10)
        ctx.line_to(12, 0)
        ctx.line_to(30, 10)
        holo_stroke(ctx, primary=primary, core=core, width=3.2)

    # Floating glowing HUD eyebrows
    def draw_brow(bx, by, rot, w=24):
        ctx.save()
        ctx.translate(bx, by)
        ctx.rotate(rot)
        ctx.new_path()
        ctx.move_to(-w / 2, 0)
        ctx.line_to(w / 2, 0)
        holo_stroke(ctx, primary=primary, core=core, width=3.4, glow_alpha=0.9)
        ctx.restore()

    if brow_mode == "happy":
        draw_brow(-22, -37, -0.18)
        draw_brow(18, -39, 0.15)
    elif brow_mode == "high_curious":
        draw_brow(-23, -45, -0.26)
        draw_brow(19, -44, 0.24)
    elif brow_mode == "suspicious":
        draw_brow(-22, -42, -0.22)
        draw_brow(19, -34, -0.15)
    elif brow_mode == "focus":
        draw_brow(-20, -27, 0.25)
        draw_brow(18, -27, -0.25)
    elif brow_mode == "shock":
        draw_brow(-24, -55, -0.35, 28)
        draw_brow(22, -57, 0.35, 28)
    elif brow_mode == "relaxed":
        draw_brow(-21, -29, -0.08)
        draw_brow(18, -31, 0.08)

    ctx.restore()


def draw_holo_snout_and_mouth(ctx, cx, cy, mouth_mode="grin", cheek_puff=0.0,
                              nose_bubble=0.0, whisker_droop=0.0, snout_scale=1.0,
                              alert=False):
    primary = H_ALERT if alert else H_CYAN
    core = H_ALERT_ICE if alert else H_ICE
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(snout_scale, snout_scale)

    # Translucent holo muzzle dome
    draw_oval_path(ctx, 8, 10, 44 + cheek_puff * 18, 28 + cheek_puff * 11)
    holo_fill_and_glow(ctx, glass_alpha=0.34, lw=2.6, with_mesh=False, with_scanlines=True, alert=alert)

    if cheek_puff > 0.2:
        draw_oval_path(ctx, -30, 18, 22 * cheek_puff, 18 * cheek_puff)
        holo_fill_and_glow(ctx, glass_alpha=0.34, lw=2.4, with_mesh=False, with_scanlines=False, alert=alert)
        draw_oval_path(ctx, 42, 16, 18 * cheek_puff, 15 * cheek_puff)
        holo_fill_and_glow(ctx, glass_alpha=0.34, lw=2.4, with_mesh=False, with_scanlines=False, alert=alert)

    # Mouth wireframe
    ctx.new_path()
    if mouth_mode == "grin":
        ctx.move_to(-12, 15)
        ctx.curve_to(6, 32, 32, 28, 42, 12)
        holo_stroke(ctx, primary=primary, core=core, width=2.8)
    elif mouth_mode == "big_laugh":
        ctx.move_to(-10, 14)
        ctx.curve_to(8, 18, 30, 16, 40, 10)
        ctx.curve_to(34, 38, 0, 40, -10, 14)
        ctx.close_path()
        ctx.set_source_rgba(*rgba(H_GREEN if not alert else primary, 0.35))
        ctx.fill_preserve()
        holo_stroke(ctx, primary=primary, core=core, width=2.8)
    elif mouth_mode == "chomp_open":
        draw_oval_path(ctx, 20, 22, 22, 19)
        ctx.set_source_rgba(*rgba(H_GOLD, 0.30))
        ctx.fill_preserve()
        holo_stroke(ctx, primary=primary, core=core, width=2.8)
    elif mouth_mode == "stuffed_chew":
        ctx.move_to(2, 20)
        ctx.curve_to(10, 27, 18, 21, 18, 18)
        ctx.curve_to(18, 21, 26, 27, 34, 19)
        holo_stroke(ctx, primary=H_GREEN, core=core, width=2.6)
    elif mouth_mode == "tongue_out":
        ctx.move_to(-8, 18)
        ctx.curve_to(8, 25, 26, 23, 36, 16)
        holo_stroke(ctx, primary=primary, core=core, width=2.6)
        ctx.save()
        ctx.translate(26, 23)
        ctx.rotate(0.30)
        draw_oval_path(ctx, 0, 5, 9, 11)
        ctx.set_source_rgba(*rgba(H_VIOLET, 0.45))
        ctx.fill_preserve()
        holo_stroke(ctx, primary=H_VIOLET, core=core, width=2.2)
        ctx.restore()
    elif mouth_mode == "tiny_o":
        draw_oval_path(ctx, 18, 21, 8, 9)
        holo_stroke(ctx, primary=primary, core=core, width=2.6)
    elif mouth_mode == "mega_yawn":
        draw_oval_path(ctx, 14, 24, 26, 29)
        ctx.set_source_rgba(*rgba(H_BLUE, 0.35))
        ctx.fill_preserve()
        holo_stroke(ctx, primary=primary, core=core, width=3.0)
    elif mouth_mode == "shock_o":
        draw_oval_path(ctx, 16, 26, 19, 24)
        ctx.set_source_rgba(*rgba(H_ALERT, 0.42))
        ctx.fill_preserve()
        holo_stroke(ctx, primary=H_ALERT, core=H_ALERT_ICE, width=3.2)
    elif mouth_mode == "sleep_smile":
        ctx.move_to(-4, 20)
        ctx.curve_to(8, 27, 22, 26, 30, 20)
        holo_stroke(ctx, primary=primary, core=core, width=2.4, glow_alpha=0.8)
    elif mouth_mode == "sniff_scrunch":
        ctx.move_to(0, 17)
        ctx.curve_to(10, 25, 24, 24, 34, 16)
        holo_stroke(ctx, primary=primary, core=core, width=2.4)

    # Glowing luminous holographic nose node
    draw_oval_path(ctx, 27, -4, 15, 11, rot=-0.12)
    ctx.set_source_rgba(*rgba(H_ALERT if alert else H_BRIGHT, 0.85))
    ctx.fill_preserve()
    holo_stroke(ctx, primary=primary, core=H_ICE if not alert else H_ALERT_ICE, width=2.6)

    # Laser-thin glowing whiskers
    ctx.new_path()
    for (wy, dy) in ((-2, -10), (5, 0), (12, 9)):
        ctx.move_to(44, wy)
        ctx.curve_to(62, wy + dy * 0.4, 74, wy + dy + whisker_droop, 86, wy + dy * 1.15 + whisker_droop)
        ctx.move_to(-18, wy + 2)
        ctx.curve_to(-36, wy + dy * 0.4, -48, wy + dy + whisker_droop, -58, wy + dy * 1.1 + whisker_droop)
    holo_stroke(ctx, primary=primary, core=core, width=1.6, glow_alpha=0.78)

    # Translucent glowing standby holo-bubble when sleeping!
    if nose_bubble > 0.0:
        br = 13 + 25 * nose_bubble
        bx = 44 + br * 0.82
        by = 4 - br * 0.25
        draw_oval_path(ctx, bx, by, br, br * 0.92)
        ctx.set_source_rgba(*rgba(H_CYAN, 0.22))
        ctx.fill_preserve()
        holo_stroke(ctx, primary=H_CYAN, core=H_ICE, width=2.0, glow_alpha=0.85)

    ctx.restore()


def draw_holo_cheese(ctx, cx, cy, rot=0.0, bitten=False, scale=1.0):
    """Draw a glowing golden HoloHUD data-cheese wedge (#FFB000)!"""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.scale(scale, scale)

    # Top glowing gold surface
    ctx.new_path()
    ctx.move_to(-48, 16)
    if not bitten:
        ctx.line_to(10, -48)
        ctx.line_to(50, 10)
    else:
        ctx.line_to(-6, -28)
        ctx.curve_to(2, -15, 16, -15, 24, -26)
        ctx.line_to(50, 10)
    ctx.close_path()
    holo_fill_and_glow(ctx, primary=H_GOLD, secondary=H_GOLD, core=H_GOLD_ICE, glass_alpha=0.38, lw=2.8, with_mesh=False, with_scanlines=True)

    # Front thickness side
    ctx.new_path()
    ctx.move_to(-48, 16)
    ctx.line_to(50, 10)
    ctx.line_to(46, 42)
    ctx.line_to(-44, 46)
    ctx.close_path()
    holo_fill_and_glow(ctx, primary=H_GOLD, secondary=H_GOLD, core=H_GOLD_ICE, glass_alpha=0.45, lw=2.8, with_mesh=False, with_scanlines=True)

    # Glowing holographic Swiss holes
    holes = [(-16, 27, 7.5), (14, 24, 9.0), (32, 30, 5.5), (-14, 3, 5.5), (22, -4, 6.2)]
    if not bitten:
        holes.append((4, -12, 7.8))
    for (hx, hy, hr) in holes:
        draw_oval_path(ctx, hx, hy, hr, hr * 0.82)
        holo_stroke(ctx, primary=H_GOLD, core=H_GOLD_ICE, width=1.6, glow_alpha=0.85)
    ctx.restore()


def draw_hud_spark(ctx, cx, cy, r=11.0, primary=H_GREEN):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.new_path()
    ctx.move_to(0, -r)
    ctx.curve_to(0, -r * 0.22, r * 0.22, 0, r, 0)
    ctx.curve_to(r * 0.22, 0, 0, r * 0.22, 0, r)
    ctx.curve_to(0, r * 0.22, -r * 0.22, 0, -r, 0)
    ctx.curve_to(-r * 0.22, 0, 0, -r * 0.22, 0, -r)
    ctx.close_path()
    ctx.set_source_rgba(*rgba(H_ICE, 0.92))
    ctx.fill_preserve()
    holo_stroke(ctx, primary=primary, core=H_ICE, width=1.8)
    ctx.restore()


def draw_hud_reticle(ctx, cx, cy, r=148.0, alert=True):
    """Sci-fi HUD target/alert brackets around the mouse."""
    primary = H_ALERT if alert else H_CYAN
    core = H_ALERT_ICE if alert else H_ICE
    ctx.save()
    ctx.set_dash([18, 12, 6, 12])
    draw_oval_path(ctx, cx, cy, r, r)
    holo_stroke(ctx, primary=primary, core=core, width=2.2, glow_alpha=0.85)
    ctx.restore()

    # Corner tick marks
    for ang in (-2.35, -0.78, 0.78, 2.35):
        x1 = cx + math.cos(ang) * (r - 12)
        y1 = cy + math.sin(ang) * (r - 12)
        x2 = cx + math.cos(ang) * (r + 18)
        y2 = cy + math.sin(ang) * (r + 18)
        ctx.new_path()
        ctx.move_to(x1, y1)
        ctx.line_to(x2, y2)
        holo_stroke(ctx, primary=primary, core=core, width=3.0, glow_alpha=0.95)


def draw_holo_terminal(ctx, cx, cy, pulse=False):
    """Floating holographic 3D HUD keyboard & glowing emerald code screen."""
    ctx.save()
    ctx.translate(cx, cy)
    # Floating vertical HUD code panel
    ctx.new_path()
    ctx.move_to(10, -56)
    ctx.line_to(80, -66)
    ctx.line_to(66, 8)
    ctx.line_to(-4, 14)
    ctx.close_path()
    holo_fill_and_glow(ctx, primary=H_GREEN, secondary=H_CYAN, core=H_ICE, glass_alpha=0.34, lw=2.4, with_mesh=False, with_scanlines=True)

    # Tiny glowing emerald code lines inside terminal
    for i in range(4):
        y0 = -44 + i * 12
        w_line = 38 if (i + (1 if pulse else 0)) % 2 == 0 else 24
        ctx.new_path()
        ctx.move_to(16 - i * 2, y0)
        ctx.line_to(16 - i * 2 + w_line, y0 - 4)
        holo_stroke(ctx, primary=H_GREEN, core=H_ICE, width=1.8, glow_alpha=0.9)

    # Floating translucent holographic keyboard deck
    ctx.new_path()
    ctx.move_to(-52, 16)
    ctx.line_to(56, 10)
    ctx.line_to(62, 26)
    ctx.line_to(-46, 32)
    ctx.close_path()
    holo_fill_and_glow(ctx, primary=H_CYAN, secondary=H_BLUE, core=H_ICE, glass_alpha=0.36, lw=2.2, with_mesh=False, with_scanlines=False)
    ctx.restore()


def draw_holo_visor(ctx, cx, cy, color=H_GREEN):
    """Sleek glowing HoloHUD cyber-visor across eyes."""
    ctx.save()
    ctx.translate(cx, cy)
    draw_rounded_rect_path(ctx, -40, -13, 78, 24, 10)
    ctx.set_source_rgba(*rgba(color, 0.24))
    ctx.fill_preserve()
    holo_stroke(ctx, primary=color, core=H_ICE, width=2.4, glow_alpha=0.92)
    ctx.restore()


def draw_holo_mug(ctx, cx, cy, rot=0.0):
    """Glowing golden #FFB000 HoloHUD energy coffee mug."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.new_path()
    ctx.arc(22, 0, 12, -math.pi * 0.45, math.pi * 0.45)
    holo_stroke(ctx, primary=H_GOLD, core=H_GOLD_ICE, width=2.6)
    draw_rounded_rect_path(ctx, -22, -22, 44, 48, 9)
    holo_fill_and_glow(ctx, primary=H_GOLD, secondary=H_GOLD, core=H_GOLD_ICE, glass_alpha=0.40, lw=2.6, with_mesh=False, with_scanlines=True)
    # Glowing 100% energy bar icon on mug
    draw_rounded_rect_path(ctx, -12, -4, 24, 10, 3)
    holo_stroke(ctx, primary=H_GREEN, core=H_ICE, width=1.8)
    ctx.restore()


def draw_holo_thruster(ctx, cx, cy, rot=0.0, big_flame=False):
    """Sleek HoloHUD twin plasma booster pack with cyan/emerald thruster cone."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    fl = 88 if big_flame else 58
    fw = 28 if big_flame else 20
    # Outer cyan plasma exhaust cone
    ctx.new_path()
    ctx.move_to(-18, 42)
    ctx.curve_to(-fw, 42 + fl * 0.55, -8, 42 + fl, 0, 42 + fl + 12)
    ctx.curve_to(10, 42 + fl, fw, 42 + fl * 0.55, 18, 42)
    ctx.close_path()
    ctx.set_source_rgba(*rgba(H_CYAN, 0.36))
    ctx.fill_preserve()
    holo_stroke(ctx, primary=H_GREEN if big_flame else H_CYAN, core=H_ICE, width=2.4)

    # Thruster housing
    draw_rounded_rect_path(ctx, -24, -40, 48, 74, 20)
    holo_fill_and_glow(ctx, primary=H_CYAN, secondary=H_VIOLET, core=H_ICE, glass_alpha=0.44, lw=2.8, with_mesh=True, with_scanlines=True)
    ctx.restore()


# ============================================================================
# 38 VOLUMETRIC HOLOHUD HOLOGRAM POSES (22 BASE + 16 FUN EXTRA SCENES)
# ============================================================================

def render_pose(name: str, out_path: Path):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, SIZE, SIZE)
    ctx = cairo.Context(surface)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    if name in ("idle_open", "idle_blink"):
        bx, by = 248, 294
        draw_emitter_pad(ctx, bx, BASELINE_Y + 2)
        draw_holo_tail(ctx, bx - 68, by + 90, "curly")
        draw_holo_ear(ctx, bx + 54, by - 118, 46, 50, rot=0.35, is_far=True)
        draw_holo_arm(ctx, bx + 56, by + 16, bx + 98, by + 54, 18, is_far=True)
        draw_holo_leg_and_foot(ctx, bx + 32, by + 92, bx + 34, BASELINE_Y - 16, 0.0, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0)
        draw_holo_body(ctx, bx, by)
        draw_holo_ear(ctx, bx - 62, by - 114, 54, 58, rot=-0.32)
        draw_holo_arm(ctx, bx - 54, by + 20, bx - 22, by + 66, 20)
        if name == "idle_open":
            draw_holo_eyes(ctx, bx + 20, by - 54, mode="open", pupil_dx=5, pupil_dy=-1, brow_mode="happy")
        else:
            draw_holo_eyes(ctx, bx + 20, by - 54, mode="happy_closed", brow_mode="relaxed")
        draw_holo_snout_and_mouth(ctx, bx + 28, by - 8, mouth_mode="grin")

    elif name in ("sniff_1", "sniff_2"):
        # Cute curious forward-leaning HoloHUD ground-scan pose — unified transform, ZERO gap!
        is_alt = (name == "sniff_2")
        bx, by = 226, 332 + (6 if is_alt else 0)
        lean = 0.72 if is_alt else 0.58

        draw_emitter_pad(ctx, bx + 20, BASELINE_Y + 2, rx=130)
        draw_holo_tail(ctx, bx - 78, by + 34, "up")
        draw_holo_leg_and_foot(ctx, bx - 48, by + 64, bx - 64, BASELINE_Y - 16, -0.04, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 18, by + 70, bx - 20, BASELINE_Y - 14, 0.04)

        ctx.save()
        ctx.translate(bx, by)
        ctx.rotate(lean)

        draw_holo_ear(ctx, 50, -114, 44, 48, rot=0.22, is_far=True)
        draw_holo_arm(ctx, 48, 8, 96, 56, 18, is_far=True)
        draw_holo_body(ctx, 0, 0, bw=156, bh=222)
        draw_holo_ear(ctx, -56, -110, 52, 56, rot=-0.18 + (0.08 if is_alt else 0.0))
        draw_holo_arm(ctx, -38, 22, 28, 72, 19)

        draw_holo_eyes(
            ctx, 20, -52,
            mode="open",
            pupil_dx=7, pupil_dy=6,
            brow_mode="high_curious" if not is_alt else "happy",
            eye_scale=0.96,
        )
        draw_holo_snout_and_mouth(
            ctx, 28, -8 + (2 if is_alt else 0),
            mouth_mode="tiny_o" if is_alt else "sniff_scrunch",
            snout_scale=0.96,
        )
        ctx.restore()

        # Gentle emerald HUD ground-scanner arcs near her nose!
        for i in range(3):
            r = 14 + i * 13 + (5 if is_alt else 0)
            ctx.new_path()
            ctx.arc(bx + 102, BASELINE_Y - 36, r, 0.15, math.pi * 0.72)
            holo_stroke(ctx, primary=H_GREEN, core=H_ICE, width=1.8, glow_alpha=0.85 - i * 0.22)

    elif name in ("walk_1", "walk_2", "walk_3", "walk_4"):
        phase = int(name[-1])
        bounce = {1: -8, 2: 2, 3: -6, 4: -14}[phase]
        tilt = {1: 0.09, 2: 0.02, 3: 0.07, 4: -0.04}[phase]
        bx, by = 248, 286 + bounce

        draw_emitter_pad(ctx, bx, BASELINE_Y + 2, rx=104)
        draw_holo_tail(ctx, bx - 68, by + 84, "walk_high" if phase in (1, 4) else "walk_low")
        draw_holo_ear(ctx, bx + 56, by - 116 + bounce * 0.35, 45, 49, rot=0.38 + tilt, is_far=True)

        far_arm_dx = {1: -10, 2: 28, 3: 84, 4: 46}[phase]
        far_arm_dy = {1: 68, 2: 64, 3: 24, 4: 46}[phase]
        draw_holo_arm(ctx, bx + 46, by + 16, bx + far_arm_dx, by + far_arm_dy, 18, is_far=True)

        if phase == 1:
            draw_holo_leg_and_foot(ctx, bx + 26, by + 88, bx + 56, BASELINE_Y - 22, -0.24, is_far=True)
            draw_holo_leg_and_foot(ctx, bx - 26, by + 90, bx - 54, BASELINE_Y - 24, 0.32)
        elif phase == 2:
            draw_holo_leg_and_foot(ctx, bx + 20, by + 88, bx + 24, BASELINE_Y - 16, 0.0, is_far=True)
            draw_holo_leg_and_foot(ctx, bx - 18, by + 90, bx - 14, BASELINE_Y - 16, 0.04)
        elif phase == 3:
            draw_holo_leg_and_foot(ctx, bx - 22, by + 90, bx - 54, BASELINE_Y - 20, 0.24, is_far=True)
            draw_holo_leg_and_foot(ctx, bx + 24, by + 88, bx + 58, BASELINE_Y - 26, -0.28)
        else:
            draw_holo_leg_and_foot(ctx, bx + 22, by + 86, bx + 34, BASELINE_Y - 28, -0.18, is_far=True)
            draw_holo_leg_and_foot(ctx, bx - 22, by + 86, bx - 26, BASELINE_Y - 24, 0.16)

        draw_holo_body(ctx, bx, by, bw=156, bh=222, tilt=tilt)
        draw_holo_ear(ctx, bx - 64, by - 110 + bounce * 0.45, 54, 58, rot=-0.35 - tilt * 1.4)

        near_arm_dx = {1: 38, 2: -18, 3: -76, 4: -38}[phase]
        near_arm_dy = {1: 42, 2: 68, 3: 44, 4: 60}[phase]
        draw_holo_arm(ctx, bx - 44, by + 20, bx + near_arm_dx, by + near_arm_dy, 19)

        draw_holo_eyes(ctx, bx + 24, by - 52, mode="open", pupil_dx=7, pupil_dy=-1, brow_mode="happy")
        draw_holo_snout_and_mouth(ctx, bx + 34, by - 6, mouth_mode="big_laugh" if phase in (1, 3) else "grin")

    elif name in ("listen_1", "listen_2"):
        is_alt = (name == "listen_2")
        bx, by = 248, 272
        tilt = 0.07 if is_alt else -0.05

        draw_emitter_pad(ctx, bx, BASELINE_Y + 2, rx=104)
        draw_holo_tail(ctx, bx - 64, by + 104, "curly")
        draw_holo_ear(ctx, bx + 54, by - 130, 48, 54, rot=0.28, is_far=True, radar=True)
        draw_holo_leg_and_foot(ctx, bx + 24, by + 104, bx + 26, BASELINE_Y - 18, 0.34, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 26, by + 106, bx - 28, BASELINE_Y - 16, 0.30)

        draw_holo_body(ctx, bx, by, bw=148, bh=250, tilt=tilt)
        draw_holo_ear(ctx, bx - 66, by - 124, 64, 70, rot=-0.22 + (0.14 if is_alt else 0.0), radar=True)

        draw_holo_arm(ctx, bx + 54, by + 12, bx + 68, by + 48, 18, is_far=True)
        draw_holo_arm(ctx, bx - 54, by + 8, bx - 102, by - 76 + (6 if is_alt else 0), 20)

        draw_holo_eyes(
            ctx, bx + 20, by - 64,
            mode="side",
            pupil_dx=(10 if is_alt else -6),
            pupil_dy=-2,
            brow_mode="suspicious" if is_alt else "high_curious",
        )
        draw_holo_snout_and_mouth(ctx, bx + 30, by - 16, mouth_mode="tiny_o" if is_alt else "grin")

        # Glowing HUD radar telemetry waves radiating from giant ear!
        for i in range(3):
            rr = 76 + i * 20 + (8 if is_alt else 0)
            ctx.new_path()
            ctx.arc(bx - 66, by - 124, rr, math.pi * 0.88, math.pi * 1.48)
            holo_stroke(ctx, primary=H_GREEN, core=H_ICE, width=1.8, glow_alpha=0.85 - i * 0.24)

    elif name in ("cheese_1", "cheese_2"):
        is_chew = (name == "cheese_2")
        bx, by = 212, 294

        draw_emitter_pad(ctx, bx + 24, BASELINE_Y + 2, rx=126)
        draw_holo_tail(ctx, bx - 68, by + 90, "curly")
        draw_holo_ear(ctx, bx + 50, by - 118, 46, 50, rot=0.32, is_far=True)
        draw_holo_leg_and_foot(ctx, bx + 30, by + 92, bx + 32, BASELINE_Y - 16, 0.0, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0)

        draw_holo_body(ctx, bx, by, bw=162, bh=230, squash_x=1.04 if is_chew else 1.0)
        draw_holo_ear(ctx, bx - 62, by - 114, 54, 58, rot=-0.30)
        draw_holo_arm(ctx, bx + 60, by + 26, bx + 130, by + 44, 18, is_far=True)

        if not is_chew:
            draw_holo_eyes(ctx, bx + 20, by - 56, mode="open", pupil_dx=8, pupil_dy=4, brow_mode="high_curious")
            draw_holo_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="chomp_open")
            draw_holo_cheese(ctx, bx + 118, by + 34, rot=-0.16, bitten=False, scale=1.05)
        else:
            draw_holo_eyes(ctx, bx + 20, by - 58, mode="happy_closed", brow_mode="happy")
            draw_holo_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="stuffed_chew", cheek_puff=1.0)
            draw_holo_cheese(ctx, bx + 124, by + 48, rot=-0.06, bitten=True, scale=1.02)
            draw_hud_spark(ctx, bx - 36, by - 78, 12, H_GOLD)
            draw_hud_spark(ctx, bx + 86, by - 90, 10, H_GOLD)

        draw_holo_arm(ctx, bx - 44, by + 34, bx + 72, by + 62, 19)

    elif name in ("groom_1", "groom_2"):
        is_ear = (name == "groom_2")
        bx, by = 248, 294
        draw_emitter_pad(ctx, bx, BASELINE_Y + 2)
        draw_holo_tail(ctx, bx - 68, by + 90, "curly")
        draw_holo_ear(ctx, bx + 54, by - 118, 46, 50, rot=0.35, is_far=True)
        draw_holo_leg_and_foot(ctx, bx + 32, by + 92, bx + 34, BASELINE_Y - 16, 0.0, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0)

        if is_ear:
            draw_holo_arm(ctx, bx + 56, by + 18, bx + 98, by + 54, 18, is_far=True)

        draw_holo_body(ctx, bx, by, bw=162, bh=230, tilt=(-0.06 if is_ear else 0.04))

        if not is_ear:
            draw_holo_ear(ctx, bx - 62, by - 114, 54, 58, rot=-0.32)
            draw_holo_eyes(ctx, bx + 18, by - 56, mode="happy_closed", brow_mode="focus")
            draw_holo_snout_and_mouth(ctx, bx + 26, by - 10, mouth_mode="tongue_out")
            draw_holo_arm(ctx, bx + 58, by + 22, bx + 68, by - 4, 18, is_far=True)
            draw_holo_arm(ctx, bx - 52, by + 22, bx - 16, by + 4, 20)
        else:
            draw_holo_ear(ctx, bx - 74, by - 82, 54, 58, rot=-1.02, folded=True)
            draw_holo_eyes(ctx, bx + 20, by - 54, mode="squint_focus", pupil_dx=-6, pupil_dy=-2, brow_mode="focus")
            draw_holo_snout_and_mouth(ctx, bx + 28, by - 8, mouth_mode="tongue_out")
            draw_holo_arm(ctx, bx - 52, by + 16, bx - 84, by - 56, 20)

        draw_hud_spark(ctx, bx - 106, by - 124, 12, H_GREEN)
        draw_hud_spark(ctx, bx + 96, by - 94, 9, H_CYAN)

    elif name == "yawn":
        bx, by = 248, 286
        draw_emitter_pad(ctx, bx, BASELINE_Y + 2, dim=True)
        draw_holo_tail(ctx, bx - 68, by + 98, "curly")
        draw_holo_ear(ctx, bx + 54, by - 126, 46, 50, rot=0.45, is_far=True)
        draw_holo_arm(ctx, bx + 52, by - 8, bx + 98, by - 138, 18, is_far=True)
        draw_holo_leg_and_foot(ctx, bx + 30, by + 98, bx + 32, BASELINE_Y - 16, 0.0, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 30, by + 98, bx - 30, BASELINE_Y - 14, 0.0)

        draw_holo_body(ctx, bx, by, bw=154, bh=244, tilt=-0.06, squash_x=0.96, squash_y=1.04)
        draw_holo_ear(ctx, bx - 66, by - 120, 54, 58, rot=-0.48)
        draw_holo_arm(ctx, bx - 50, by - 4, bx - 102, by - 132, 20)

        draw_holo_eyes(ctx, bx + 18, by - 64, mode="yawn_squeeze", brow_mode="relaxed")
        draw_holo_snout_and_mouth(ctx, bx + 24, by - 14, mouth_mode="mega_yawn")

    elif name in ("sleep_1", "sleep_2"):
        is_big = (name == "sleep_2")
        bx, by = 226, 386 - (4 if is_big else 0)

        draw_emitter_pad(ctx, bx + 16, BASELINE_Y + 2, rx=148, dim=True)
        draw_holo_tail(ctx, bx - 104, by + 32, "sleep")
        draw_holo_leg_and_foot(ctx, bx - 88, by + 32, bx - 114, BASELINE_Y - 18, -0.32, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 64, by + 36, bx - 76, BASELINE_Y - 15, -0.10)

        ctx.save()
        ctx.translate(bx, by)
        ctx.rotate(math.pi / 2.0 - 0.04)
        draw_holo_body(ctx, 0, 0, bw=134 + (8 if is_big else 0), bh=240)
        ctx.restore()

        draw_holo_ear(ctx, bx + 80, by - 60, 42, 46, rot=0.55, is_far=True, folded=True)
        draw_holo_ear(ctx, bx + 18, by - 66, 50, 54, rot=-0.35, folded=True)
        draw_holo_arm(ctx, bx + 52, by + 40, bx + 106, BASELINE_Y - 18, 19)

        draw_holo_eyes(ctx, bx + 78, by - 10, mode="sleep_closed", brow_mode="relaxed", eye_scale=0.92)
        draw_holo_snout_and_mouth(
            ctx, bx + 98, by + 24,
            mouth_mode="sleep_smile",
            nose_bubble=(1.0 if is_big else 0.28),
            whisker_droop=5.0,
            snout_scale=0.95,
        )

    elif name in ("dance_1", "dance_2"):
        is_alt = (name == "dance_2")
        bx, by = 248, 286
        tilt = -0.15 if not is_alt else 0.15

        draw_emitter_pad(ctx, bx, BASELINE_Y + 2, rx=118)
        draw_holo_tail(ctx, bx - 68, by + 84, "walk_high" if not is_alt else "up")
        draw_holo_ear(ctx, bx + 54, by - 120, 46, 50, rot=0.42 if not is_alt else 0.20, is_far=True)

        if not is_alt:
            draw_holo_arm(ctx, bx + 48, by - 4, bx + 124, by - 118, 18, is_far=True)
            draw_holo_leg_and_foot(ctx, bx + 20, by + 90, bx + 20, BASELINE_Y - 16, 0.05, is_far=True)
            draw_holo_leg_and_foot(ctx, bx - 28, by + 88, bx - 84, BASELINE_Y - 46, -0.42)
        else:
            draw_holo_arm(ctx, bx + 52, by + 14, bx + 112, by + 56, 18, is_far=True)
            draw_holo_leg_and_foot(ctx, bx + 26, by + 88, bx + 84, BASELINE_Y - 46, -0.35, is_far=True)
            draw_holo_leg_and_foot(ctx, bx - 22, by + 90, bx - 20, BASELINE_Y - 16, -0.05)

        draw_holo_body(ctx, bx, by, bw=156, bh=226, tilt=tilt, squash_x=1.02, squash_y=0.98)
        draw_holo_ear(ctx, bx - 64, by - 114, 54, 58, rot=-0.22 if not is_alt else -0.48)

        if not is_alt:
            draw_holo_arm(ctx, bx - 48, by + 18, bx + 16, by + 54, 20)
        else:
            draw_holo_arm(ctx, bx - 48, by - 2, bx - 122, by - 116, 20)

        draw_holo_eyes(
            ctx, bx + (14 if not is_alt else 24), by - 54,
            mode="happy_closed" if is_alt else "open",
            pupil_dx=6, pupil_dy=-4,
            brow_mode="high_curious" if not is_alt else "happy",
        )
        draw_holo_snout_and_mouth(ctx, bx + (22 if not is_alt else 32), by - 8, mouth_mode="big_laugh")

        # Holo emerald & violet beat sparkles!
        draw_hud_spark(ctx, bx + (142 if not is_alt else -140), by - 134, 15, H_GREEN)
        draw_hud_spark(ctx, bx + (-112 if not is_alt else 132), by - 54, 11, H_VIOLET)

    elif name in ("jump_1", "jump_2"):
        is_peak = (name == "jump_2")
        bx, by = 248, 250 if is_peak else 274
        tilt = 0.14 if not is_peak else 0.05

        # Emitter ring stays gently glowing below while mouse leaps upward!
        draw_emitter_pad(ctx, bx, BASELINE_Y + 4, rx=84 if is_peak else 102, dim=is_peak)
        draw_holo_tail(ctx, bx - 72, by + 84, "walk_low" if not is_peak else "walk_high")
        draw_holo_ear(ctx, bx + 54, by - 124, 46, 52, rot=0.52, is_far=True)
        draw_holo_arm(ctx, bx + 48, by - 2, bx + 124, by - 94 if is_peak else by - 78, 18, is_far=True)

        if not is_peak:
            draw_holo_leg_and_foot(ctx, bx - 28, by + 90, bx - 68, by + 160, 0.55, is_far=True)
            draw_holo_leg_and_foot(ctx, bx + 26, by + 86, bx + 68, by + 132, -0.30)
        else:
            draw_holo_leg_and_foot(ctx, bx + 30, by + 86, bx + 84, by + 136, -0.45, is_far=True)
            draw_holo_leg_and_foot(ctx, bx - 30, by + 86, bx - 84, by + 138, 0.50)

        draw_holo_body(
            ctx, bx, by, bw=154, bh=224, tilt=tilt,
            squash_x=0.95 if not is_peak else 1.03,
            squash_y=1.06 if not is_peak else 0.97,
        )
        draw_holo_ear(ctx, bx - 68, by - 118, 54, 58, rot=-0.55)
        draw_holo_arm(ctx, bx - 48, by, bx - 122, by - 90 if is_peak else by - 66, 20)

        draw_holo_eyes(
            ctx, bx + 22, by - 52,
            mode="happy_closed" if is_peak else "open",
            pupil_dx=7, pupil_dy=-4,
            brow_mode="high_curious",
        )
        draw_holo_snout_and_mouth(ctx, bx + 32, by - 6, mouth_mode="big_laugh")
        draw_hud_spark(ctx, bx + 136, by - 112, 13, H_GREEN)
        draw_hud_spark(ctx, bx - 134, by - 104, 11, H_CYAN)

    elif name in ("hacker_1", "hacker_2"):
        is_alt = (name == "hacker_2")
        bx, by = 204, 300
        draw_emitter_pad(ctx, bx + 42, BASELINE_Y + 2, rx=142)
        draw_holo_tail(ctx, bx - 68, by + 84, "curly")
        draw_holo_ear(ctx, bx + 52, by - 118, 46, 50, rot=0.35, is_far=True)
        draw_holo_leg_and_foot(ctx, bx + 28, by + 88, bx + 32, BASELINE_Y - 16, 0.0, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 28, by + 90, bx - 28, BASELINE_Y - 14, 0.0)

        draw_holo_body(ctx, bx, by, bw=158, bh=226, tilt=0.07)
        draw_holo_ear(ctx, bx - 60, by - 114, 54, 58, rot=-0.30)
        draw_holo_arm(ctx, bx + 52, by + 18, bx + 124, by + (64 if not is_alt else 46), 18, is_far=True)

        draw_holo_eyes(ctx, bx + 24, by - 54, mode="open", pupil_dx=8, pupil_dy=4, brow_mode="happy")
        draw_holo_visor(ctx, bx + 24, by - 54, color=H_GREEN)
        draw_holo_snout_and_mouth(ctx, bx + 32, by - 8, mouth_mode="grin" if not is_alt else "tongue_out")

        draw_holo_terminal(ctx, bx + 144, by + 68, pulse=is_alt)
        draw_holo_arm(ctx, bx - 44, by + 22, bx + 98, by + (50 if not is_alt else 70), 19)

    elif name in ("chase_1", "chase_2"):
        is_hop = (name == "chase_2")
        bx, by = 248, 266 if is_hop else 284
        tilt = 0.14 if not is_hop else 0.08

        draw_emitter_pad(ctx, bx, BASELINE_Y + 2, rx=104, dim=is_hop)
        draw_holo_tail(ctx, bx - 70, by + 84, "walk_high")
        draw_holo_ear(ctx, bx + 56, by - 120, 46, 50, rot=0.45, is_far=True)
        draw_holo_arm(ctx, bx + 48, by - 4, bx + 126, by - (112 if is_hop else 86), 18, is_far=True)

        if not is_hop:
            draw_holo_leg_and_foot(ctx, bx + 26, by + 88, bx + 62, BASELINE_Y - 22, -0.28, is_far=True)
            draw_holo_leg_and_foot(ctx, bx - 26, by + 90, bx - 58, BASELINE_Y - 26, 0.36)
        else:
            draw_holo_leg_and_foot(ctx, bx + 26, by + 86, bx + 64, by + 148, -0.35, is_far=True)
            draw_holo_leg_and_foot(ctx, bx - 26, by + 88, bx - 64, by + 154, 0.44)

        draw_holo_body(ctx, bx, by, bw=154, bh=222, tilt=tilt, squash_x=0.97, squash_y=1.04)
        draw_holo_ear(ctx, bx - 66, by - 114, 54, 58, rot=-0.42)
        draw_holo_arm(ctx, bx - 44, by + 6, bx + 84, by - (98 if is_hop else 62), 20)

        draw_holo_eyes(ctx, bx + 24, by - 54, mode="open", pupil_dx=8, pupil_dy=-9, brow_mode="high_curious")
        draw_holo_snout_and_mouth(ctx, bx + 34, by - 8, mouth_mode="big_laugh")

    elif name in ("knock_1", "knock_2"):
        is_wave = (name == "knock_2")
        bx, by = 248, 294

        draw_emitter_pad(ctx, bx, BASELINE_Y + 2)
        draw_holo_tail(ctx, bx - 68, by + 90, "curly")
        draw_holo_ear(ctx, bx + 54, by - 118, 46, 50, rot=0.32, is_far=True)
        draw_holo_arm(ctx, bx + 56, by + 18, bx + 98, by + 56, 18, is_far=True)
        draw_holo_leg_and_foot(ctx, bx + 32, by + 92, bx + 34, BASELINE_Y - 16, 0.0, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0)

        draw_holo_body(ctx, bx, by, bw=162, bh=230, tilt=(0.04 if not is_wave else -0.05))
        draw_holo_ear(ctx, bx - 62, by - 114, 54, 58, rot=-0.30)

        if not is_wave:
            draw_holo_eyes(ctx, bx + 20, by - 56, mode="open", pupil_dx=2, pupil_dy=0, brow_mode="high_curious")
            draw_holo_snout_and_mouth(ctx, bx + 26, by - 10, mouth_mode="tiny_o")
            draw_holo_arm(ctx, bx - 48, by + 20, bx + 62, by + 20, 21)
            # Glowing emerald HUD touch-ripple right on the glass!
            for r in (22, 36):
                draw_oval_path(ctx, bx + 66, by + 20, r, r)
                holo_stroke(ctx, primary=H_GREEN, core=H_ICE, width=1.8, glow_alpha=0.8)
        else:
            draw_holo_eyes(ctx, bx + 20, by - 56, mode="happy_closed", brow_mode="happy")
            draw_holo_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="big_laugh")
            draw_holo_arm(ctx, bx - 48, by + 10, bx - 122, by - 96, 20)
            ctx.new_path()
            ctx.arc(bx - 124, by - 98, 28, math.pi * 0.95, math.pi * 1.48)
            holo_stroke(ctx, primary=H_GREEN, core=H_ICE, width=2.4)

    elif name == "roll_1":
        # Glowing HoloHUD energy sphere centered cleanly for 360° QML spin!
        cx, cy = 256, 300
        # Spinning outer HUD gyro rings
        ctx.save()
        ctx.set_dash([16, 10])
        draw_oval_path(ctx, cx, cy, 126, 126)
        holo_stroke(ctx, primary=H_GREEN, core=H_ICE, width=2.0, glow_alpha=0.82)
        ctx.restore()

        draw_oval_path(ctx, cx, cy, 106, 102)
        holo_fill_and_glow(ctx, glass_alpha=0.44, lw=3.6, with_mesh=True, with_scanlines=True)

        draw_holo_ear(ctx, cx - 56, cy - 72, 42, 44, rot=-0.55, folded=True)
        draw_holo_ear(ctx, cx + 44, cy - 78, 38, 40, rot=0.55, is_far=True, folded=True)
        draw_holo_eyes(ctx, cx + 12, cy - 16, mode="yawn_squeeze", brow_mode="happy", eye_scale=0.86)
        draw_holo_snout_and_mouth(ctx, cx + 24, cy + 20, mouth_mode="tiny_o", snout_scale=0.88)

    elif name == "roll_2":
        bx, by = 248, 298
        draw_emitter_pad(ctx, bx, BASELINE_Y + 2)
        draw_holo_tail(ctx, bx - 68, by + 88, "curly")
        draw_holo_ear(ctx, bx + 56, by - 114, 46, 50, rot=0.52, is_far=True, folded=True)
        draw_holo_arm(ctx, bx + 54, by + 20, bx + 104, by + 44, 18, is_far=True)
        draw_holo_leg_and_foot(ctx, bx + 34, by + 90, bx + 44, BASELINE_Y - 16, 0.14, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 32, by + 92, bx - 38, BASELINE_Y - 14, -0.14)

        draw_holo_body(ctx, bx, by, bw=162, bh=226, tilt=0.07)
        draw_holo_ear(ctx, bx - 64, by - 110, 54, 58, rot=-0.52, folded=True)
        draw_holo_arm(ctx, bx - 50, by + 16, bx - 74, by - 78, 19)

        draw_holo_eyes(ctx, bx + 20, by - 52, mode="dizzy", brow_mode="high_curious")
        draw_holo_snout_and_mouth(ctx, bx + 28, by - 6, mouth_mode="grin")

    elif name in ("bubbles_1", "bubbles_2"):
        is_watch = (name == "bubbles_2")
        bx, by = 228, 294

        draw_emitter_pad(ctx, bx + 10, BASELINE_Y + 2)
        draw_holo_tail(ctx, bx - 68, by + 90, "curly")
        draw_holo_ear(ctx, bx + 54, by - 118, 46, 50, rot=0.35, is_far=True)
        draw_holo_arm(ctx, bx + 54, by + 20, bx + 94, by + 56, 18, is_far=True)
        draw_holo_leg_and_foot(ctx, bx + 32, by + 92, bx + 34, BASELINE_Y - 16, 0.0, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0)

        draw_holo_body(ctx, bx, by, bw=162, bh=230, tilt=(-0.05 if is_watch else 0.03))
        draw_holo_ear(ctx, bx - 62, by - 114, 54, 58, rot=-0.32)

        wx, wy = (bx + 104, by + 18) if is_watch else (bx + 114, by - 10)
        draw_holo_arm(ctx, bx - 44, by + 22, wx - 22, wy + 28, 19)
        ctx.new_path()
        ctx.move_to(wx - 22, wy + 28)
        ctx.line_to(wx + 6, wy - 8)
        holo_stroke(ctx, primary=H_VIOLET, core=H_ICE, width=2.8)
        draw_oval_path(ctx, wx + 14, wy - 20, 14, 18, rot=0.25)
        ctx.set_source_rgba(*rgba(H_CYAN, 0.28))
        ctx.fill_preserve()
        holo_stroke(ctx, primary=H_CYAN, core=H_ICE, width=2.4)

        if not is_watch:
            draw_holo_eyes(ctx, bx + 20, by - 56, mode="open", pupil_dx=8, pupil_dy=1, brow_mode="happy")
            draw_holo_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="tiny_o", cheek_puff=0.72)
        else:
            draw_holo_eyes(ctx, bx + 20, by - 58, mode="open", pupil_dx=6, pupil_dy=-9, brow_mode="high_curious")
            draw_holo_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="grin")

    elif name in ("coffee_1", "coffee_2"):
        is_buzz = (name == "coffee_2")
        bx, by = 236, 294

        draw_emitter_pad(ctx, bx + 8, BASELINE_Y + 2)
        draw_holo_tail(ctx, bx - 68, by + 90, "up" if is_buzz else "curly")
        draw_holo_ear(ctx, bx + 54, by - 118, 46, 50, rot=(0.24 if is_buzz else 0.36), is_far=True)
        draw_holo_leg_and_foot(ctx, bx + 32, by + 92, bx + 34, BASELINE_Y - 16, 0.0, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0)

        draw_holo_body(ctx, bx, by, bw=162, bh=230, squash_x=(0.98 if is_buzz else 1.0), squash_y=(1.03 if is_buzz else 1.0))
        draw_holo_ear(ctx, bx - 62, by - 114, 54, 58, rot=(-0.22 if is_buzz else -0.34))

        if not is_buzz:
            draw_holo_arm(ctx, bx + 56, by + 20, bx + 98, by + 32, 18, is_far=True)
            draw_holo_eyes(ctx, bx + 20, by - 56, mode="happy_closed", brow_mode="relaxed")
            draw_holo_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="sleep_smile")
            draw_holo_mug(ctx, bx + 78, by + 30, rot=-0.08)
            draw_holo_arm(ctx, bx - 44, by + 24, bx + 56, by + 38, 19)
        else:
            draw_holo_arm(ctx, bx + 56, by + 16, bx + 114, by - 22, 18, is_far=True)
            draw_holo_mug(ctx, bx + 124, by - 36, rot=0.18)
            draw_holo_eyes(ctx, bx + 20, by - 56, mode="wide", pupil_dx=4, pupil_dy=0, brow_mode="shock", eye_scale=1.08)
            draw_holo_snout_and_mouth(ctx, bx + 28, by - 6, mouth_mode="big_laugh")
            draw_holo_arm(ctx, bx - 48, by + 14, bx - 106, by - 44, 19)
            draw_hud_spark(ctx, bx - 118, by - 88, 14, H_GREEN)
            draw_hud_spark(ctx, bx + 102, by - 112, 12, H_GOLD)

    elif name in ("jetpack_1", "jetpack_2"):
        big_flame = (name == "jetpack_2")
        bx, by = 264, 266
        draw_emitter_pad(ctx, bx - 10, BASELINE_Y + 4, rx=86, dim=True)

        ctx.save()
        ctx.translate(bx, by)
        ctx.rotate(0.62)

        draw_holo_thruster(ctx, -84, 16, rot=0.18, big_flame=big_flame)
        draw_holo_tail(ctx, -64, 96, "walk_low")
        draw_holo_ear(ctx, 50, -116, 44, 48, rot=0.38, is_far=True)
        draw_holo_arm(ctx, 48, -14, 116, -98, 18, is_far=True)
        draw_holo_leg_and_foot(ctx, 22, 92, 14, 154, 0.65, is_far=True)
        draw_holo_leg_and_foot(ctx, -24, 92, -36, 156, 0.72)

        draw_holo_body(ctx, 0, 0, bw=152, bh=220)
        draw_holo_ear(ctx, -58, -112, 52, 56, rot=-0.42)
        draw_holo_arm(ctx, -40, -10, 62, -106, 20)

        draw_holo_eyes(ctx, 20, -54, mode="open", pupil_dx=6, pupil_dy=-4, brow_mode="high_curious")
        draw_holo_visor(ctx, 18, -54, color=H_CYAN)
        draw_holo_snout_and_mouth(ctx, 28, -8, mouth_mode="big_laugh")
        ctx.restore()

    elif name in ("juggle_1", "juggle_2"):
        is_alt = (name == "juggle_2")
        bx, by = 248, 294

        draw_emitter_pad(ctx, bx, BASELINE_Y + 2)
        draw_holo_tail(ctx, bx - 68, by + 90, "curly")
        draw_holo_ear(ctx, bx + 54, by - 118, 46, 50, rot=0.34, is_far=True)
        draw_holo_leg_and_foot(ctx, bx + 32, by + 92, bx + 34, BASELINE_Y - 16, 0.0, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 30, by + 94, bx - 30, BASELINE_Y - 14, 0.0)

        draw_holo_arm(ctx, bx + 54, by + 12, bx + 114, by + (-44 if not is_alt else 24), 18, is_far=True)

        draw_holo_body(ctx, bx, by, bw=160, bh=228, tilt=(-0.04 if not is_alt else 0.04))
        draw_holo_ear(ctx, bx - 62, by - 114, 54, 58, rot=-0.32)
        draw_holo_arm(ctx, bx - 50, by + 14, bx - 112, by + (24 if not is_alt else -44), 20)

        draw_holo_eyes(ctx, bx + 20, by - 56, mode="open", pupil_dx=(4 if not is_alt else -3), pupil_dy=-9, brow_mode="high_curious")
        draw_holo_snout_and_mouth(ctx, bx + 28, by - 10, mouth_mode="grin")

    elif name == "startle":
        # HUD ALERT MODE — Crimson #FF3366 glitch flash + targeting reticle!
        bx, by = 250, 250
        draw_emitter_pad(ctx, bx, BASELINE_Y + 4, rx=118, alert=True)
        draw_hud_reticle(ctx, bx, by - 8, r=156.0, alert=True)

        draw_holo_tail(ctx, bx - 72, by + 84, "shock", alert=True)
        draw_holo_ear(ctx, bx + 64, by - 128, 46, 52, rot=0.68, is_far=True, alert=True)
        draw_holo_arm(ctx, bx + 54, by + 4, bx + 132, by - 60, 18, alert=True, is_far=True)
        draw_holo_leg_and_foot(ctx, bx + 32, by + 88, bx + 72, by + 150, 0.48, alert=True, is_far=True)
        draw_holo_leg_and_foot(ctx, bx - 32, by + 88, bx - 74, by + 150, -0.48, alert=True)

        draw_holo_body(ctx, bx, by, bw=154, bh=226, squash_x=0.95, squash_y=1.05, alert=True)
        draw_holo_ear(ctx, bx - 72, by - 122, 54, 60, rot=-0.72, alert=True)
        draw_holo_arm(ctx, bx - 54, by + 4, bx - 130, by - 56, 20, alert=True)

        draw_holo_eyes(ctx, bx + 18, by - 50, mode="wide", pupil_dx=2, pupil_dy=0, brow_mode="shock", alert=True)
        draw_holo_snout_and_mouth(ctx, bx + 26, by + 2, mouth_mode="shock_o", alert=True)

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
        print(f"Rendered HoloHUD sprite: {dst.name}")

    if args.sheet:
        # Build a dark HoloHUD cosmos contact sheet (#051428 vs #092947) so hologram glow shines!
        import subprocess, tempfile
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            tiles = []
            for idx, sp in enumerate(generated):
                tile = tmp_dir / f"tile_{idx:02d}.png"
                subprocess.run([
                    "magick",
                    "-size", "128x256", "xc:#030c18",
                    "-size", "128x256", "xc:#0a2540",
                    "+append",
                    "(", str(sp), "-resize", "238x238", ")",
                    "-gravity", "center",
                    "-compose", "Over",
                    "-composite",
                    "-gravity", "south",
                    "-font", "DejaVu-Sans-Bold",
                    "-fill", "#00f0ff",
                    "-undercolor", "#020812cc",
                    "-pointsize", "15",
                    "-annotate", "+0+4", sp.stem,
                    str(tile),
                ], check=True)
                tiles.append(str(tile))
            args.sheet.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run([
                "magick", "montage",
                *tiles,
                "-tile", "6x",
                "-geometry", "+6+6",
                "-background", "#02060d",
                str(args.sheet),
            ], check=True)
        print(f"HoloHUD contact sheet saved to {args.sheet}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
