import json
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 720, 1280
BOX_W, BOX_H, BOX_Y = 600, 660, 230
RADIUS = 24
TEXT_MAX_W = 640


def fit_font(draw: ImageDraw.ImageDraw, text: str, font_path: str, size: int, min_size: int = 26) -> ImageFont.FreeTypeFont:
    while size > min_size:
        font = ImageFont.truetype(font_path, size)
        if draw.textlength(text, font=font) <= TEXT_MAX_W:
            return font
        size -= 2
    return ImageFont.truetype(font_path, min_size)


def main() -> None:
    if len(sys.argv) != 5:
        sys.exit("usage: make_product_card.py PHOTO FONT_FILE CARD.json OUT.png")
    photo_path, font_path, spec_path, out_path = sys.argv[1:5]
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    tag = spec.get("tag", "")
    title = spec["title"]
    subtitle = spec.get("subtitle", "")

    photo = ImageOps.exif_transpose(Image.open(photo_path)).convert("RGB")

    bg = ImageOps.fit(photo, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(28))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.45).convert("RGBA")

    fg = photo.copy()
    fg.thumbnail((BOX_W, BOX_H), Image.LANCZOS)
    x = (W - fg.width) // 2
    y = BOX_Y + (BOX_H - fg.height) // 2

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((x + 6, y + 10, x + fg.width + 6, y + fg.height + 10), RADIUS, fill=(0, 0, 0, 150))
    bg = Image.alpha_composite(bg, shadow.filter(ImageFilter.GaussianBlur(14)))

    mask = Image.new("L", fg.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, fg.width - 1, fg.height - 1), RADIUS, fill=255)
    bg.paste(fg, (x, y), mask)

    measure = ImageDraw.Draw(bg)
    lines = []
    if tag:
        lines.append((tag, fit_font(measure, tag, font_path, 28), 930, (255, 255, 255, 215)))
    lines.append((title, fit_font(measure, title, font_path, 44), 985, (255, 255, 255, 255)))
    if subtitle:
        lines.append((subtitle, fit_font(measure, subtitle, font_path, 30), 1040, (255, 255, 255, 230)))

    text_shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(text_shadow)
    for text, font, ty, _ in lines:
        sd.text((W // 2 + 2, ty + 2), text, font=font, fill=(0, 0, 0, 180), anchor="mm")
    bg = Image.alpha_composite(bg, text_shadow.filter(ImageFilter.GaussianBlur(3)))

    d = ImageDraw.Draw(bg)
    for text, font, ty, fill in lines:
        d.text((W // 2, ty), text, font=font, fill=fill, anchor="mm")

    bg.convert("RGB").save(out_path)


if __name__ == "__main__":
    main()
