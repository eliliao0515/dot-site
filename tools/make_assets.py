#!/usr/bin/env python3
"""Make PWA icons and copy/optimise App screenshots from UIR/. Run once: python3 website/tools/make_assets.py"""
import pathlib
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[2]
WEB = ROOT / "website"
GREEN, YELLOW, YSHADOW, INK = (6, 163, 90), (255, 212, 59), (224, 168, 0), (28, 28, 30)


def icon(size, circle_ratio, rounded=False):
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if rounded:
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=GREEN)
    else:
        d.rectangle([0, 0, S, S], fill=GREEN)
    r = S * circle_ratio / 2
    cx, cy = S / 2, S / 2 - r * 0.06
    halo = r * 1.22
    d.ellipse([cx - halo, cy - halo, cx + halo, cy + halo], fill=(43, 178, 116))
    off = r * 0.13
    d.ellipse([cx - r, cy - r + off, cx + r, cy + r + off], fill=YSHADOW)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YELLOW)
    dot = r * 0.26
    d.ellipse([cx - dot, cy - dot, cx + dot, cy + dot], fill=INK)
    return im.resize((size, size), Image.LANCZOS)


out = WEB / "play/icons"
icon(192, 0.56).save(out / "icon-192.png", optimize=True)
icon(512, 0.56).save(out / "icon-512.png", optimize=True)
icon(512, 0.44).save(out / "icon-maskable-512.png", optimize=True)
icon(192, 0.44).save(out / "icon-maskable-192.png", optimize=True)
icon(180, 0.56).convert("RGB").save(out / "apple-touch-icon.png", optimize=True)
icon(64, 0.62, rounded=True).save(WEB / "assets/favicon.png", optimize=True)

SCREENS = {
    "home": "C2｜首頁（收斂版）@1x.png",
    "question": "練習題目（可切換答對／答錯）@1x.png",
    "symbol": "C2｜符號頁面@1x.png",
    "codex": "C2｜個人頁面＋圖鑑@1x.png",
    "calendar": "C2｜練習日曆@1x.png",
    "join": "加入教室@1x.png",
    "teacher": "開一間教室（老師）@1x.png",
    "waiting": "教室等待室（老師）@1x.png",
    "settings": "設定@1x.png",
}
for key, name in SCREENS.items():
    im = Image.open(ROOT / "UIR" / name).convert("RGB")
    im = im.crop((0, 0, 390, min(im.height, 844)))
    im.save(WEB / f"assets/screens/{key}.webp", "WEBP", quality=88, method=6)
print("ok")


# The UIR join screenshot predates the centred layout in ClassroomView.swift (JoinScreen):
# title centred in the header, scanner + PIN block centred horizontally and vertically.
def centred_join():
    src = Image.open(ROOT / "UIR" / SCREENS["join"]).convert("RGB")
    bg = src.getpixel((5, 800))
    out = Image.new("RGB", (390, 844), bg)
    out.paste(src.crop((0, 0, 390, 56)), (0, 0))                 # status-bar area
    out.paste(src.crop((16, 56, 106, 108)), (16, 56))              # back pill
    title = src.crop((110, 64, 206, 100))
    out.paste(title, ((390 - title.width) // 2, 64))               # centred title
    top, bottom = 122, 662                                         # scanner .. teacher link
    block = src.crop((0, top, 390, bottom))
    scanner = src.crop((16, top, 294, top + 276))
    ImageDraw.Draw(block).rectangle([0, 0, 390, 276], fill=bg)
    block.paste(scanner, ((390 - scanner.width) // 2, 0))
    y = 108 + ((844 - 108) - block.height) // 2
    out.paste(block, (0, y))
    out.save(WEB / "assets/screens/join.webp", "WEBP", quality=88, method=6)


centred_join()
print("join centred")
