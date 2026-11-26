"""Tao 4 anh avatar PNG (512x512) cho bo suu tap DCC -> nft-assets/<token_id>.png

Chay: d:\\Study\\IS355\\.venv\\Scripts\\python.exe tools\\make_assets.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "nft-assets"
SIZE = 512

# token_id: (ten, mau nen tren, mau nen duoi, mau nhan vat, ky hieu)
CHARS = {
    1: ("Cyber Warrior", (40, 10, 60), (200, 30, 90), (255, 90, 120), "sword"),
    2: ("Data Wizard", (10, 20, 70), (60, 60, 200), (150, 140, 255), "hat"),
    3: ("AI Explorer", (5, 50, 50), (20, 160, 140), (90, 240, 200), "visor"),
    4: ("Blockchain Guardian", (40, 30, 5), (200, 140, 20), (255, 210, 80), "shield"),
}


def font(size):
    for name in ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def gradient(top, bottom):
    img = Image.new("RGB", (SIZE, SIZE))
    d = ImageDraw.Draw(img)
    for y in range(SIZE):
        t = y / (SIZE - 1)
        d.line([(0, y), (SIZE, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    return img


def draw_char(token_id, name, top, bottom, color, kind):
    img = gradient(top, bottom)
    d = ImageDraw.Draw(img, "RGBA")
    # luoi mach dien tu phia sau
    for i in range(0, SIZE, 32):
        d.line([(i, 0), (i, SIZE)], fill=(255, 255, 255, 18))
        d.line([(0, i), (SIZE, i)], fill=(255, 255, 255, 18))
    # hao quang
    d.ellipse([96, 56, 416, 376], fill=color + (40,))
    # than + dau
    d.rounded_rectangle([136, 300, 376, 470], radius=70, fill=color)
    d.ellipse([176, 120, 336, 280], fill=(250, 225, 200))
    # mat
    d.ellipse([214, 186, 236, 208], fill=(30, 30, 40))
    d.ellipse([276, 186, 298, 208], fill=(30, 30, 40))
    d.arc([226, 214, 286, 250], 20, 160, fill=(120, 40, 40), width=4)

    if kind == "sword":        # bang deo + kiem
        d.rectangle([176, 160, 336, 176], fill=(255, 60, 90))
        d.polygon([(400, 120), (414, 120), (414, 360), (400, 360)], fill=(220, 230, 240))
        d.rectangle([380, 350, 434, 364], fill=(120, 80, 30))
    elif kind == "hat":        # mu phu thuy + sao
        d.polygon([(166, 150), (346, 150), (256, 20)], fill=(70, 50, 190))
        d.rectangle([156, 140, 356, 158], fill=(90, 70, 220))
        for k in range(5):
            a = math.radians(k * 72 - 90)
            x, y = 256 + 18 * math.cos(a), 90 + 18 * math.sin(a)
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 230, 120))
    elif kind == "visor":      # kinh VR + angten
        d.rounded_rectangle([190, 176, 322, 214], radius=14, fill=(20, 220, 200, 220))
        d.line([(256, 120), (256, 80)], fill=(200, 255, 245), width=5)
        d.ellipse([244, 66, 268, 90], fill=(120, 255, 230))
    elif kind == "shield":     # khien hinh khoi
        d.polygon([(256, 320), (330, 350), (320, 430), (256, 470), (192, 430), (182, 350)], fill=(255, 235, 150))
        for x, y in ((236, 370), (276, 370), (256, 410)):
            d.rectangle([x - 14, y - 14, x + 14, y + 14], outline=(150, 100, 10), width=4)

    # nhan ten
    d.rounded_rectangle([20, 20, 140, 60], radius=12, fill=(0, 0, 0, 110))
    d.text((80, 40), f"#{token_id}", font=font(26), fill="white", anchor="mm")
    d.rectangle([0, 470, SIZE, SIZE], fill=(0, 0, 0, 140))
    d.text((SIZE // 2, 491), name, font=font(28), fill="white", anchor="mm")
    return img


def main():
    OUT.mkdir(exist_ok=True)
    for token_id, (name, top, bottom, color, kind) in CHARS.items():
        path = OUT / f"{token_id}.png"
        draw_char(token_id, name, top, bottom, color, kind).save(path)
        print("saved", path)


if __name__ == "__main__":
    main()
