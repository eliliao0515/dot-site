#!/usr/bin/env python3
"""Edit the raw screen recording into the 16:9 demo video for the website.

Cuts idle moments, adds a stage title + caption beside the phone, and intro/outro cards.
Needs ffmpeg, Pillow and qrcode.
Usage: make_video.py /path/to/raw-recording.mp4
Writes website/assets/demo.mp4 and website/assets/demo-poster.jpg
"""
import pathlib, subprocess, sys, tempfile
import qrcode
from PIL import Image, ImageDraw, ImageFont

WEB = pathlib.Path(__file__).resolve().parents[1]
SRC = pathlib.Path(sys.argv[1])
URL = "https://eliliao0515.github.io/dot-site/"
W, H, FPS = 1920, 1080, 30
FONT = "/System/Library/AssetsV2/com_apple_MobileAsset_Font8/86ba2c91f017a3749571a82f2c6d890ac7ffb2fb.asset/AssetData/PingFang.ttc"
SEMI, MED = 10, 6  # PingFang TC Semibold / Medium

GREEN, GREEN_D, GREEN_L = (6, 163, 90), (4, 128, 74), (43, 178, 116)
YELLOW, YELLOW_D = (255, 212, 59), (224, 168, 0)
BG, INK, INK2 = (247, 248, 244), (28, 28, 30), (85, 89, 95)

STAGES = ["每天 5 題", "符號圖鑑", "教室模式", "貼心設定", "連續天數"]
# (stage, start, end, caption) in seconds of the raw recording
CLIPS = [
    (0, 0.0, 1.5, "首頁按一下，\n開始今天的 5 題"),
    (0, 3.3, 5.2, "看符號、選意思，\n題型有好幾種"),
    (0, 5.2, 8.0, "在模擬的手機畫面裡\n找找看"),
    (0, 8.0, 11.5, "答對了，\n還會告訴你為什麼"),
    (0, 11.5, 12.2, "答錯也沒關係，\n溫和說明正確答案"),
    (0, 13.9, 16.0, "答錯也沒關係，\n溫和說明正確答案"),
    (0, 16.0, 17.3, "完成！\n今天的火焰點亮了"),
    (1, 17.3, 19.0, "學會的符號\n收進圖鑑"),
    (1, 19.0, 23.2, "每個符號都有說明，\n還能再練習一次"),
    (2, 28.0, 32.3, "掃 QR 碼或輸入號碼，\n加入教室"),
    (2, 34.4, 37.6, "老師開一間教室，\n設定人數和題目"),
    (2, 37.6, 41.0, "大家掃碼加入，\n一起練習"),
    (3, 43.0, 45.9, "字可以放大，\n看得更清楚"),
    (3, 47.0, 50.5, "每天提醒你\n練習一下"),
    (4, 52.8, 55.4, "每天練習，\n火焰連成一串"),
]

PH_H = 960
PH_W = round(PH_H * 1206 / 2622 / 2) * 2   # keep even
PH_X, PH_Y = 1490 - PH_W // 2, (H - PH_H) // 2


def font(size, idx=SEMI):
    return ImageFont.truetype(FONT, size, index=idx)


def text(d, xy, s, size, fill, idx=SEMI, bold=0, anchor="la", spacing=18):
    d.multiline_text(xy, s, font=font(size, idx), fill=fill, anchor=anchor, spacing=spacing,
                     stroke_width=bold, stroke_fill=fill)


def logo(d, x, y, color=INK):
    d.ellipse([x, y + 8, x + 56, y + 64], fill=YELLOW_D)
    d.ellipse([x, y, x + 56, y + 56], fill=YELLOW)
    d.ellipse([x + 19, y + 19, x + 37, y + 37], fill=INK)
    text(d, (x + 76, y + 28), "Dot", 52, color, bold=1, anchor="lm")


def stage_card(stage, caption):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # right green panel with halo behind the phone
    d.rounded_rectangle([1060, -80, W + 80, H + 80], radius=80, fill=GREEN)
    cx, cy = PH_X + PH_W // 2, H // 2
    for r, c in ((470, (24, 171, 104)), (400, GREEN_L)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    # phone bezel
    d.rounded_rectangle([PH_X - 14, PH_Y - 14, PH_X + PH_W + 14, PH_Y + PH_H + 14], radius=70, fill=INK)
    # left column
    logo(d, 120, 90)
    chip = f"{stage + 1} / {len(STAGES)}"
    d.rounded_rectangle([120, 300, 290, 364], radius=32, fill=GREEN_D)
    text(d, (205, 332), chip, 36, (255, 255, 255), anchor="mm")
    text(d, (120, 400), STAGES[stage], 128, INK, bold=1)
    text(d, (124, 600), caption, 66, INK2, idx=MED, spacing=26)
    # stage progress
    for k, name in enumerate(STAGES):
        x = 124 + k * 168
        on = k == stage
        d.rounded_rectangle([x, 930, x + 148, 942], radius=6, fill=GREEN if k <= stage else (227, 231, 225))
        text(d, (x, 960), name, 30, INK if on else INK2, idx=SEMI if on else MED)
    return im


def qr_image(size):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    q.add_data(URL); q.make(fit=True)
    m = q.get_matrix(); n = len(m); cell = size // n
    im = Image.new("RGB", (n * cell, n * cell), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for y, row in enumerate(m):
        for x, v in enumerate(row):
            if v:
                d.rectangle([x * cell, y * cell, (x + 1) * cell - 1, (y + 1) * cell - 1], fill=INK)
    return im


def green_card(kind):
    im = Image.new("RGB", (W, H), GREEN)
    d = ImageDraw.Draw(im)
    if kind == "intro":
        cx, cy, r = W // 2, 400, 170
        d.ellipse([cx - r - 70, cy - r - 70, cx + r + 70, cy + r + 70], fill=GREEN_L)
        d.ellipse([cx - r, cy - r + 22, cx + r, cy + r + 22], fill=YELLOW_D)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YELLOW)
        d.ellipse([cx - 44, cy - 44, cx + 44, cy + 44], fill=INK)
        text(d, (W // 2, 760), "看得懂，就會用。", 120, (255, 255, 255), bold=1, anchor="mm")
        text(d, (W // 2, 900), "Dot 示範影片", 56, (255, 255, 255), idx=MED, anchor="mm")
    else:
        text(d, (160, 360), "現在就試玩", 128, (255, 255, 255), bold=1)
        text(d, (164, 560), "用手機掃右邊的 QR 碼，\n不用下載，直接玩 5 題。", 64, (255, 255, 255), idx=MED, spacing=26)
        text(d, (164, 820), URL.replace("https://", ""), 44, (255, 255, 255), idx=MED)
        q = qr_image(520)
        pad = 44
        x, y = 1300, (H - q.height) // 2
        d.rounded_rectangle([x - pad, y - pad, x + q.width + pad, y + q.height + pad + 10], radius=48, fill=(4, 110, 64))
        d.rounded_rectangle([x - pad, y - pad, x + q.width + pad, y + q.height + pad], radius=48, fill=(255, 255, 255))
        im.paste(q, (x, y))
    return im


def run(args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def main():
    tmp = pathlib.Path(tempfile.mkdtemp())
    mask = Image.new("L", (PH_W, PH_H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, PH_W - 1, PH_H - 1], radius=56, fill=255)
    mask.save(tmp / "mask.png")
    enc = ["-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2"]
    parts = []

    def still(name, im, dur):
        im.save(tmp / f"{name}.png")
        out = tmp / f"{name}.mp4"
        run(["-loop", "1", "-t", str(dur), "-i", str(tmp / f"{name}.png"),
             "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
             "-vf", f"fps={FPS},format=yuv420p", "-shortest", *enc, str(out)])
        parts.append(out)

    still("intro", green_card("intro"), 2.5)
    for k, (stage, a, b, cap) in enumerate(CLIPS):
        bg = tmp / f"bg{k}.png"
        stage_card(stage, cap).save(bg)
        out = tmp / f"clip{k}.mp4"
        run(["-loop", "1", "-i", str(bg), "-ss", str(a), "-to", str(b), "-i", str(SRC), "-loop", "1", "-i", str(tmp / "mask.png"),
             "-filter_complex",
             f"[1:v]fps={FPS},scale={PH_W}:{PH_H}:flags=lanczos,format=rgba[ph];[2:v]format=gray[m];"
             f"[ph][m]alphamerge[phr];[0:v][phr]overlay={PH_X}:{PH_Y}:shortest=1,format=yuv420p[v]",
             "-map", "[v]", "-map", "1:a", "-shortest", *enc, str(out)])
        parts.append(out)
    still("outro", green_card("outro"), 4.5)

    (tmp / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
    joined = tmp / "joined.mp4"
    run(["-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"), "-c", "copy", str(joined)])
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(joined)]))
    run(["-i", str(joined),
         "-vf", f"fade=in:st=0:d=0.4,fade=out:st={dur - 0.5:.2f}:d=0.5",
         "-af", f"afade=in:st=0:d=0.3,afade=out:st={dur - 0.5:.2f}:d=0.5",
         "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-profile:v", "high", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(WEB / "assets/demo.mp4")])
    run(["-ss", "1.2", "-i", str(WEB / "assets/demo.mp4"), "-frames:v", "1", "-q:v", "4", str(WEB / "assets/demo-poster.jpg")])
    print(f"demo.mp4 {dur:.1f}s")


if sys.argv[1] == "--preview":  # make_video.py --preview OUTDIR : just render the cards
    o = pathlib.Path(sys.argv[2])
    stage_card(0, CLIPS[3][3]).save(o / "card.png")
    green_card("intro").save(o / "intro.png")
    green_card("outro").save(o / "outro.png")
else:
    main()
