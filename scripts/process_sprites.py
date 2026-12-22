#!/usr/bin/env python3
"""Post-processes generated storybook mouse illustrations into clean,
transparent, baseline-aligned 512x512 RGBA PNG sprites using ImageMagick.

Preserves fine whiskers while removing white edge halos so sprites look
crisp on both dark and light KDE Plasma wallpapers.
"""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

CANVAS_SIZE = 512
TARGET_HEIGHT = 430
BASELINE_Y = 478


def run_magick(args: list[str]) -> str:
    proc = subprocess.run(
        ["magick", *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def derive_sleeping_source(sniff_src: Path, blink_src: Path, out_src: Path) -> None:
    """Create a cozy sleeping storybook mouse by softening sniff_2 into a
    tucked-down loaf and seamlessly grafting the closed sleeping eyelid from
    idle_blink onto the eye region."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        eyelid_patch = tmp_dir / "eyelid.png"
        eye_mask = tmp_dir / "eye_mask.png"

        # Inspect dimensions of source images
        bw, bh = map(int, run_magick(["identify", "-format", "%w %h", str(blink_src)]).split())
        sw, sh = map(int, run_magick(["identify", "-format", "%w %h", str(sniff_src)]).split())

        # Extract the peaceful closed-eye region from idle_blink (~x=51%..63%, y=31%..40%)
        crop_w = int(bw * 0.125)
        crop_h = int(bh * 0.095)
        crop_x = int(bw * 0.505)
        crop_y = int(bh * 0.305)

        # Create a soft radial alpha feather mask so the eyelid blends invisibly into the fur
        run_magick([
            "-size", f"{crop_w}x{crop_h}",
            "radial-gradient:white-black",
            "-level", "15%,75%",
            str(eye_mask),
        ])

        run_magick([
            str(blink_src),
            "-crop", f"{crop_w}x{crop_h}+{crop_x}+{crop_y}",
            "+repage",
            "-rotate", "14",
            "-resize", f"{int(sw * 0.135)}x{int(sh * 0.11)}!",
            "(", str(eye_mask), "-resize", f"{int(sw * 0.135)}x{int(sh * 0.11)}!", ")",
            "-alpha", "off",
            "-compose", "CopyOpacity",
            "-composite",
            str(eyelid_patch),
        ])

        # Place feathered closed eye directly over sniff_2's glossy open eye (~x=66.5%, y=54.5%)
        dst_x = int(sw * 0.655)
        dst_y = int(sh * 0.545)

        run_magick([
            str(sniff_src),
            str(eyelid_patch),
            "-geometry", f"+{dst_x}+{dst_y}",
            "-compose", "Over",
            "-composite",
            # Slightly flatten into a cozy curled sleeping ball
            "-background", "white",
            "-gravity", "south",
            "-resize", f"{int(sw * 1.03)}x{int(sh * 0.90)}!",
            "-extent", f"{sw}x{sh}",
            str(out_src),
        ])


def apply_pose_variant(src: Path, out: Path, variant: str) -> None:
    """Create subtle, painterly companion animation frames from master artwork."""
    if not variant or variant == "none":
        run_magick([str(src), str(out)])
        return

    w, h = map(int, run_magick(["identify", "-format", "%w %h", str(src)]).split())

    if variant == "sniff_alt":
        # Slight curious forward dip & nose tilt
        run_magick([
            str(src),
            "-background", "white",
            "-virtual-pixel", "white",
            "-distort", "SRT", "1.02,0.98 2.2",
            str(out),
        ])
    elif variant == "walk_3":
        # Forward stride reach: slightly stretched horizontally and tilted gently forward
        run_magick([
            str(src),
            "-background", "white",
            "-virtual-pixel", "white",
            "-distort", "SRT", "1.03,0.97 1.8",
            str(out),
        ])
    elif variant == "walk_4":
        # Soft step-down passing frame: subtly taller & lifted tail feel
        run_magick([
            str(src),
            "-background", "white",
            "-virtual-pixel", "white",
            "-distort", "SRT", "0.98,1.03 -1.6",
            str(out),
        ])
    elif variant == "groom_2":
        # Cute head-nod upward motion while washing face & ears
        run_magick([
            str(src),
            "-background", "white",
            "-virtual-pixel", "white",
            "-distort", "SRT", "0.985,1.025 -2.6",
            str(out),
        ])
    elif variant == "yawn":
        # Sleepy upward stretch from closed-eye sitting pose
        run_magick([
            str(src),
            "-background", "white",
            "-virtual-pixel", "white",
            "-distort", "SRT", "0.95,1.08 -3.2",
            str(out),
        ])
    elif variant == "sleep_2":
        # Gentle deep sleeping breath expansion
        run_magick([
            str(src),
            "-background", "white",
            "-virtual-pixel", "white",
            "-gravity", "south",
            "-resize", f"{int(w * 1.015)}x{int(h * 1.045)}!",
            "-extent", f"{w}x{h}",
            str(out),
        ])
    elif variant == "startle":
        # Alert upright startle pop with slightly brightened catchlights & perked posture
        run_magick([
            str(src),
            "-background", "white",
            "-virtual-pixel", "white",
            "-distort", "SRT", "0.95,1.07 -2.5",
            str(out),
        ])
    elif variant == "dance_1":
        # Joyful rhythmic dance lean to the left with buoyant upward groove
        run_magick([
            str(src),
            "-background", "white",
            "-virtual-pixel", "white",
            "-distort", "SRT", "0.97,1.04 -9.5",
            str(out),
        ])
    elif variant == "dance_2":
        # Opposite playful dance groove lean to the right
        run_magick([
            str(src),
            "-background", "white",
            "-virtual-pixel", "white",
            "-distort", "SRT", "1.03,0.98 9.5",
            str(out),
        ])
    elif variant == "jump_1":
        # Enthusiastic forward-upward bunny-hop takeoff leap
        run_magick([
            str(src),
            "-background", "white",
            "-virtual-pixel", "white",
            "-distort", "SRT", "1.06,0.96 -14.0",
            str(out),
        ])
    elif variant == "jump_2":
        # Joyful airborne leap arch descending happily
        run_magick([
            str(src),
            "-background", "white",
            "-virtual-pixel", "white",
            "-distort", "SRT", "1.05,0.97 10.0",
            str(out),
        ])
    else:
        run_magick([str(src), str(out)])


def process_single_sprite(
    src_path: Path,
    dst_path: Path,
    fuzz_percent: int = 9,
    height_scale: float = 0.88,
    variant: str = "none",
) -> None:
    """Remove pure-white background cleanly without eroding delicate whiskers
    and without leaving white halos on dark wallpapers, then align to BASELINE_Y."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        work_src = tmp_dir / "work_src.png"
        flooded = tmp_dir / "flooded.png"
        alpha_mask = tmp_dir / "alpha.png"
        fringe_band = tmp_dir / "fringe_band.png"
        refined_alpha = tmp_dir / "refined_alpha.png"
        matted = tmp_dir / "matted.png"
        trimmed = tmp_dir / "trimmed.png"

        apply_pose_variant(src_path, work_src, variant)

        # 1. Exterior flood-fill from pure white border -> preserves all interior cream fur
        run_magick([
            str(work_src),
            "-alpha", "set",
            "-bordercolor", "white",
            "-border", "3",
            "-fuzz", f"{fuzz_percent}%",
            "-fill", "none",
            "-draw", "color 0,0 floodfill",
            "-shave", "3x3",
            str(flooded),
        ])

        # 2. Extract initial binary alpha mask (white = subject, black = background)
        run_magick([str(flooded), "-alpha", "extract", str(alpha_mask)])

        # 3. Build a 2-pixel boundary band around transparent exterior pixels so we ONLY
        #    soft-matte & defringe the outer edge (leaving interior fur & whiskers intact!)
        run_magick([
            str(alpha_mask),
            "(", "+clone", "-morphology", "Erode", "Disk:2.2", ")",
            "-compose", "MinusSrc",
            "-composite",
            str(fringe_band),
        ])

        # 4. In the boundary band, compute soft alpha from pixel darkness relative to white
        #    (near-white fringe becomes semi-transparent instead of a harsh white halo!)
        run_magick([
            str(work_src),
            "-colorspace", "Gray",
            "-negate",
            # White (0 after negate) -> transparent, darker than ~86% gray -> opaque
            "-level", "4%,24%",
            # Restrict this soft alpha strictly to the 2px boundary band; keep interior 100% opaque
            str(fringe_band),
            "-compose", "Multiply",
            "-composite",
            "(", str(alpha_mask), "-morphology", "Erode", "Disk:2.2", ")",
            "-compose", "Lighten",
            "-composite",
            str(refined_alpha),
        ])

        # 5. Apply refined alpha AND gently darken boundary fringe pixels (white-defringe)
        #    so anti-aliased edge pixels blend seamlessly onto dark wallpapers too
        run_magick([
            str(work_src),
            "(", "+clone", "-modulate", "82,115,100", ")",
            str(fringe_band),
            "-compose", "Over",
            "-composite",
            str(refined_alpha),
            "-alpha", "off",
            "-compose", "CopyOpacity",
            "-composite",
            str(matted),
        ])

        # 6. Trim transparent bounding box
        run_magick([
            str(matted),
            "-trim",
            "+repage",
            str(trimmed),
        ])

        dims = run_magick(["identify", "-format", "%w %h", str(trimmed)]).split()
        w, h = int(dims[0]), int(dims[1])
        if w <= 0 or h <= 0:
            raise RuntimeError(f"Trimmed image is empty for {src_path}")

        # 7. Scale proportionally using pose-specific height_scale and lock feet to BASELINE_Y
        max_w = int(CANVAS_SIZE * 0.90)
        max_h = int(TARGET_HEIGHT * height_scale)
        scale = min(max_w / w, max_h / h)
        new_w = max(1, int(round(w * scale)))
        new_h = max(1, int(round(h * scale)))

        offset_x = (CANVAS_SIZE - new_w) // 2
        offset_y = max(10, BASELINE_Y - new_h)

        dst_path.parent.mkdir(parents=True, exist_ok=True)
        run_magick([
            "-size", f"{CANVAS_SIZE}x{CANVAS_SIZE}",
            "xc:none",
            "(", str(trimmed), "-filter", "Lanczos", "-resize", f"{new_w}x{new_h}!", ")",
            "-geometry", f"+{offset_x}+{offset_y}",
            "-compose", "Over",
            "-composite",
            "-strip",
            f"PNG32:{dst_path}",
        ])


def build_contact_sheet(sprite_paths: list[Path], out_path: Path) -> None:
    """Create a split light/dark background contact sheet for visual QA."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        tiles: list[str] = []
        for idx, sp in enumerate(sprite_paths):
            tile = tmp_dir / f"tile_{idx:02d}.png"
            run_magick([
                "-size", "128x256", "xc:#ece9e2",
                "-size", "128x256", "xc:#1c222d",
                "+append",
                "(", str(sp), "-resize", "238x238", ")",
                "-gravity", "center",
                "-compose", "Over",
                "-composite",
                "-gravity", "south",
                "-font", "DejaVu-Sans-Bold",
                "-fill", "#ffffff",
                "-undercolor", "#000000aa",
                "-pointsize", "15",
                "-annotate", "+0+4", sp.stem,
                str(tile),
            ])
            tiles.append(str(tile))

        out_path.parent.mkdir(parents=True, exist_ok=True)
        run_magick([
            "montage",
            *tiles,
            "-tile", "6x",
            "-geometry", "+6+6",
            "-background", "#2b303a",
            str(out_path),
        ])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mapping_json", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--sheet", type=Path, default=None)
    args = parser.parse_args()

    mapping = json.loads(args.mapping_json.read_text(encoding="utf-8"))
    processed: list[Path] = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        sleep_base = tmp_dir / "sleep_base.png"
        if "_sleep_recipe" in mapping:
            recipe = mapping.pop("_sleep_recipe")
            derive_sleeping_source(Path(recipe["sniff"]), Path(recipe["blink"]), sleep_base)

        for name, entry in mapping.items():
            src_val = entry["src"] if isinstance(entry, dict) else entry
            src = sleep_base if src_val == "@SLEEP_BASE" else Path(src_val)
            height_scale = float(entry.get("height_scale", 0.88)) if isinstance(entry, dict) else 0.88
            fuzz = int(entry.get("fuzz", 9)) if isinstance(entry, dict) else 9
            variant = str(entry.get("variant", "none")) if isinstance(entry, dict) else "none"

            dst = args.output_dir / f"{name}.png"
            print(f"Processing {name} <- {src.name} (scale={height_scale}, variant={variant})")
            process_single_sprite(src, dst, fuzz_percent=fuzz, height_scale=height_scale, variant=variant)
            processed.append(dst)

    if args.sheet and processed:
        build_contact_sheet(processed, args.sheet)
        print(f"Contact sheet saved to {args.sheet}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
