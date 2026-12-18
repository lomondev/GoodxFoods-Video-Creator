import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 720, 176
ROW_Y, ROW_H = 56, 72
PAD_X = 32
LOGO_MAX_W = 200
GAP = 14
NAME = "GoodsxFoods"
PHONE = "ໂທ 020 5544 9973"


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit("usage: make_header.py LOGO.png FONT_FILE OUT.png")
    logo_path, font_path, out_path = sys.argv[1:4]

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), round(128 * (1 - y / (H - 1))))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    shade.putalpha(grad.resize((W, H)))
    canvas = Image.alpha_composite(canvas, shade)

    logo = Image.open(logo_path).convert("RGBA")
    scale = min(ROW_H / logo.height, LOGO_MAX_W / logo.width)
    logo = logo.resize((max(1, round(logo.width * scale)), max(1, round(logo.height * scale))), Image.LANCZOS)
    cy = ROW_Y + ROW_H // 2
    canvas.alpha_composite(logo, (PAD_X, cy - logo.height // 2))

    name_font = ImageFont.truetype(font_path, 34)
    phone_font = ImageFont.truetype(font_path, 30)
    name_xy = (PAD_X + logo.width + GAP, cy)
    phone_xy = (W - PAD_X, cy)

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.text((name_xy[0] + 2, name_xy[1] + 2), NAME, font=name_font, fill=(0, 0, 0, 170), anchor="lm")
    sd.text((phone_xy[0] + 2, phone_xy[1] + 2), PHONE, font=phone_font, fill=(0, 0, 0, 170), anchor="rm")
    canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(3)))

    d = ImageDraw.Draw(canvas)
    d.text(name_xy, NAME, font=name_font, fill=(255, 255, 255, 255), anchor="lm")
    d.text(phone_xy, PHONE, font=phone_font, fill=(255, 255, 255, 255), anchor="rm")

    name_right = name_xy[0] + d.textlength(NAME, font=name_font)
    phone_left = phone_xy[0] - d.textlength(PHONE, font=phone_font)
    if name_right + 24 > phone_left:
        sys.exit(f"header overlap: name ends {name_right:.0f}px, phone starts {phone_left:.0f}px; shrink logo")

    canvas.save(out_path)


if __name__ == "__main__":
    main()
