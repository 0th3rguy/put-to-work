# -*- coding: utf-8 -*-
"""make_icon.py — 生成 assets/app.ico（多尺寸）与菜单用的 folder.ico。"""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "assets"
S = 1024  # 大图绘制后缩，边缘更干净


def gradient(size, top, bot):
    g = Image.new("RGBA", (size, size))
    d = ImageDraw.Draw(g)
    for y in range(size):
        t = y / (size - 1)
        d.line([(0, y), (size, y)], fill=(
            round(top[0] + (bot[0] - top[0]) * t),
            round(top[1] + (bot[1] - top[1]) * t),
            round(top[2] + (bot[2] - top[2]) * t),
            255))
    return g


def app_icon():
    """蓝色圆角方块 + 白色「下放入托盘」。"""
    size = S
    bg = gradient(size, (74, 141, 255), (28, 82, 200))

    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, size - 1, size - 1], radius=int(size * 0.225), fill=255)

    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(bg, (0, 0), mask)

    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    W = (255, 255, 255, 255)

    cx = size // 2
    stroke = int(size * 0.085)

    # 箭头：竖杆 + 三角头（整体在托盘上方）
    shaft_top = int(size * 0.175)
    shaft_bot = int(size * 0.470)
    d.rounded_rectangle([cx - stroke // 2, shaft_top,
                         cx + stroke // 2, shaft_bot],
                        radius=stroke // 2, fill=W)
    head_half = int(size * 0.150)
    head_tip = int(size * 0.625)
    d.polygon([(cx, head_tip),
               (cx - head_half, shaft_bot - int(size * 0.012)),
               (cx + head_half, shaft_bot - int(size * 0.012))], fill=W)

    # 托盘：U 形（竖 - 底 - 竖，转折处圆角）
    left = int(size * 0.185)
    right = int(size * 0.815)
    top = int(size * 0.690)
    bot = int(size * 0.805)
    d.line([(left, top), (left, bot), (right, bot), (right, top)],
           fill=W, width=stroke, joint="curve")

    canvas = Image.alpha_composite(canvas, layer)
    return canvas


def folder_icon():
    """黄色文件夹，用于右键菜单项。"""
    size = S
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([int(size * .07), int(size * .22),
                         int(size * .45), int(size * .40)],
                        radius=int(size * .06), fill=(240, 173, 78, 255))
    d.rounded_rectangle([int(size * .07), int(size * .34),
                         int(size * .93), int(size * .82)],
                        radius=int(size * .08), fill=(255, 205, 112, 255))
    d.rounded_rectangle([int(size * .07), int(size * .34),
                         int(size * .93), int(size * .50)],
                        radius=int(size * .08), fill=(255, 222, 150, 255))
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    app = app_icon()
    app.resize((256, 256), Image.LANCZOS).save(OUT / "app.png")
    app.save(OUT / "app.ico", format="ICO", sizes=[
        (16, 16), (20, 20), (24, 24), (32, 32), (40, 40),
        (48, 48), (64, 64), (128, 128), (256, 256)])
    folder_icon().save(OUT / "folder.ico", format="ICO",
                       sizes=[(16, 16), (24, 24), (32, 32), (48, 48)])
    print("icons ->", OUT)


if __name__ == "__main__":
    main()
