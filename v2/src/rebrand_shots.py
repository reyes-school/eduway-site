#!/usr/bin/env python3
"""Make EduWay-branded copies of the Steam Plaza app screenshots.

    python3 src/rebrand_shots.py

Reads site/assets/img/{app-*,web-*}.webp and writes site/assets/img/ew-*.webp:
the Steam Plaza logo and name are replaced by the EduWay mark and name, and the
green Steam Plaza brand colour is shifted to EduWay blue. The originals stay for
the Steam Plaza case page.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "site", "assets", "img")
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
NAVY = (11, 42, 85)
BLUE_HUE = 211 / 360  # #0071e3


def font(w, sz):
    try:
        return ImageFont.truetype(INTER.format(w), sz)
    except OSError:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sz)


def to_blue(im):
    """Shift green hues (Steam Plaza brand) to EduWay blue, keeping lightness and saturation."""
    hsv = np.array(im.convert("HSV")).astype(np.float32)
    h, s = hsv[..., 0] * 360 / 255.0, hsv[..., 1] / 255.0
    ramp = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
    # smooth weights so pale background gradients do not band
    w = ramp(h, 75, 105) * (1 - ramp(h, 165, 185)) * ramp(s, 0.10, 0.30)
    shifted = hsv.copy(); shifted[..., 0] = BLUE_HUE * 255
    orig = np.array(im.convert("RGB")).astype(np.float32)
    blue = np.array(Image.fromarray(shifted.astype(np.uint8), "HSV").convert("RGB")).astype(np.float32)
    out = orig * (1 - w[..., None]) + blue * w[..., None]
    return Image.fromarray(out.round().astype(np.uint8), "RGB")


def wipe(im, box, sample_x):
    """Fill box row by row with the colour found at sample_x on that row (keeps soft gradients)."""
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        d.line([(x0, y), (x1, y)], fill=im.getpixel((sample_x, y)))


def mark(size):
    m = Image.open(os.path.join(IMG, "eduway-mark.png")).convert("RGBA")
    return m.resize((size, size), Image.LANCZOS)


def brand_phone(src, dst, x_logo, x_name, sub=None, recolor=True):
    im = Image.open(os.path.join(IMG, src)).convert("RGB")
    if recolor:
        im = to_blue(im)
    wipe(im, (x_logo - 6, 12, x_name - 4, 84), x_logo - 10)
    wipe(im, (x_name - 2, 12, x_name + 170, 50), x_logo - 10)
    if sub is not None:
        wipe(im, (x_name - 2, 50, x_name + 170, 78), x_logo - 8)
    im = im.convert("RGBA")
    im.alpha_composite(mark(56), (x_logo + 8, 18))
    d = ImageDraw.Draw(im)
    d.text((x_name, 16), "EduWay", font=font("Bold", 23), fill=(29, 29, 31))
    if sub is not None:
        d.text((x_name, 52), sub, font=font("Medium", 18), fill=(110, 110, 115))
    im.convert("RGB").save(os.path.join(IMG, dst), "WEBP", quality=88, method=6)


def brand_web(src, dst, banner=None):
    im = to_blue(Image.open(os.path.join(IMG, src)).convert("RGB"))
    wipe(im, (12, 12, 190, 52), 6)
    if banner:  # replace the Steam Plaza aviation banner with an EduWay one
        x0, y0, x1, y1 = 826, 360, 1254, 488
        card = Image.new("RGB", (x1 - x0, y1 - y0))
        g = np.linspace(0, 1, x1 - x0)[None, :, None]
        a, b = np.array([232, 242, 252]), np.array([214, 238, 251])
        card = Image.fromarray(np.repeat((a * (1 - g) + b * g), y1 - y0, 0).astype(np.uint8))
        msk = Image.new("L", card.size, 0)
        ImageDraw.Draw(msk).rounded_rectangle((0, 0, card.width - 1, card.height - 1), 18, fill=255)
        # clear what was under the old banner, then paste the new card
        wipe(im, (x0 - 2, y0 - 2, x1 + 2, y1 + 2), x1 + 6)
        im.paste(card, (x0, y0), msk)
    im = im.convert("RGBA")
    im.alpha_composite(mark(34), (20, 16))
    d = ImageDraw.Draw(im)
    d.text((66, 17), "EduWay", font=font("Bold", 14), fill=(29, 29, 31))
    d.text((66, 36), "Education platform", font=font("Medium", 10), fill=(110, 110, 115))
    if banner:
        d.text((844, 376), "EduWay", font=font("SemiBold", 11), fill=(0, 113, 227))
        d.multiline_text((844, 395), banner[0], font=font("Bold", 18), fill=NAVY, spacing=4)
        bx, by = 844, 446
        d.rounded_rectangle((bx, by, bx + 150, by + 26), 8, fill=(0, 113, 227))
        d.text((bx + 75, by + 13), banner[1], font=font("SemiBold", 11), fill="white", anchor="mm")
        big = mark(104)
        im.alpha_composite(big, (1128, 372))
    im.convert("RGB").save(os.path.join(IMG, dst), "WEBP", quality=88, method=6)


if __name__ == "__main__":
    brand_phone("app-parent-green.webp", "ew-parent.webp", 22, 108)
    brand_phone("app-award.webp", "ew-award.webp", 22, 108)
    brand_phone("app-teacher.webp", "ew-teacher.webp", 105, 190)
    brand_phone("app-parent-violet.webp", "ew-parent-violet.webp", 22, 108, recolor=False)
    brand_web("web-dashboard.webp", "ew-dashboard.webp", ("Maktabingiz —\nbitta ekranda", "Yangilik eʼlon qilish →"))
    brand_web("web-reports.webp", "ew-reports.webp")
    print("ok")
