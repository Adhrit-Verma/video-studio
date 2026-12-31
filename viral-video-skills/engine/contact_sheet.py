"""
Build a labelled 4x3 PNG contact sheet from keyframe stills in out/stills/ for visual QA critique.
Usage: python engine/contact_sheet.py --stills <dir> --out <contact_sheet.png> [--fps 30] [--title "..."]
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def _load_font(size: int) -> ImageFont.ImageFont:
    for p in [
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def build_contact_sheet(stills_dir: Path, out_path: Path, fps: float = 30.0, title: str = "Visual QA Contact Sheet") -> None:
    files = sorted(
        [p for p in stills_dir.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")],
        key=lambda p: p.name,
    )
    if not files:
        raise FileNotFoundError(f"No stills found in {stills_dir}")

    files = files[:12]
    cols, rows = 4, 3
    tile_w, tile_h = 324, 576  # 9:16 exact ratio
    pad = 16
    header_h = 56
    label_h = 32

    sheet_w = pad + cols * (tile_w + pad)
    sheet_h = header_h + pad + rows * (tile_h + label_h + pad)

    sheet = Image.new("RGB", (sheet_w, sheet_h), (18, 18, 22))
    draw = ImageDraw.Draw(sheet)

    title_font = _load_font(24)
    label_font = _load_font(16)
    draw.rectangle([0, 0, sheet_w, header_h], fill=(28, 28, 36))
    draw.text((pad, 15), f"{title}   ({len(files)} keyframes @ {int(fps)} fps)", fill=(255, 242, 0), font=title_font)

    for i, path in enumerate(files):
        col = i % cols
        row = i // cols
        x = pad + col * (tile_w + pad)
        y = header_h + pad + row * (tile_h + label_h + pad)

        img = Image.open(path).convert("RGB")
        img = img.resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        sheet.paste(img, (x, y + label_h))

        m = re.search(r"(\d+)", path.stem)
        frame = int(m.group(1)) if m else i
        sec = frame / max(fps, 1.0)
        mm = int(sec // 60)
        ss = sec - mm * 60
        label = f"#{i + 1:02d}  {mm:02d}:{ss:04.1f}  ·  f{frame:04d}"
        draw.rectangle([x, y, x + tile_w, y + label_h], fill=(32, 32, 42))
        draw.text((x + 10, y + 7), label, fill=(235, 235, 242), font=label_font)
        draw.rectangle([x, y, x + tile_w, y + label_h + tile_h], outline=(68, 68, 86), width=1)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, optimize=True)
    print(f"[qa] Saved contact sheet: {out_path} ({sheet_w}x{sheet_h})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--title", default="Visual QA Contact Sheet")
    args = ap.parse_args()
    build_contact_sheet(Path(args.stills), Path(args.out), fps=args.fps, title=args.title)


if __name__ == "__main__":
    main()
