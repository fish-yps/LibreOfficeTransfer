# -*- coding: utf-8 -*-
"""生成 LibreOfficeTransfer 图标：毛玻璃质感 + 文档转换箭头。

先在 1024 高分辨率下渲染再缩小，保证小尺寸也平滑（抗锯齿）。
输出 app/assets/LibreOfficeTransfer.ico 与多尺寸 png（16~512）。
用法：.venv\\Scripts\\python.exe make_icon.py
"""
from __future__ import annotations

import os
from PIL import Image, ImageDraw, ImageFilter

RENDER = 1024  # 渲染分辨率（高一点抗锯齿）
SIZE = 512
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "assets")

# 配色：深蓝玻璃底 + 白色文档 + 青色转换箭头
BLUE_TOP = (52, 104, 168)
BLUE_BOTTOM = (10, 22, 40)
DOC_WHITE = (246, 248, 251)
DOC_SHADOW = (6, 14, 26)
LINE_GRAY = (178, 188, 200)
ARROW = (74, 203, 255)
RIM = (140, 185, 240)


def lerp(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def draw_icon(S=RENDER):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    m = S * 0.055               # 外边距
    r = S * 0.23                # 圆角半径

    # 圆角矩形遮罩（所有元素最后都裁进这个形状）
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([m, m, S - m, S - m], radius=r, fill=255)

    # ---- 圆角方形渐变底 ----
    bg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bg)
    y0, y1 = int(S * 0.045), int(S * 0.955)
    for y in range(y0, y1):
        t = (y - y0) / (y1 - y0)
        bd.line([(S * 0.045, y), (S * 0.955, y)], fill=lerp(BLUE_TOP, BLUE_BOTTOM, t) + (255,))
    img.alpha_composite(Image.composite(bg, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask))

    # ---- 斜向玻璃反光带（左上亮，柔和） ----
    band = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bnd = ImageDraw.Draw(band)
    bnd.polygon([(S * 0.02, S * 0.55), (S * 0.34, S * 0.02), (S * 0.52, S * 0.02), (S * 0.20, S * 0.55)],
                fill=(255, 255, 255, 24))
    band = band.filter(ImageFilter.GaussianBlur(S * 0.05))
    img.alpha_composite(Image.composite(band, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask))

    # ---- 白色文档（带柔和投影，无折角） ----
    x0, x1 = S * 0.285, S * 0.625
    y0, y1 = S * 0.25, S * 0.66
    # 投影（右下偏移的暗色圆角矩形）
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x0 + S * 0.012, y0 + S * 0.016, x1 + S * 0.012, y1 + S * 0.016],
                         radius=S * 0.028, fill=DOC_SHADOW + (80,))
    sh = sh.filter(ImageFilter.GaussianBlur(S * 0.012))
    img.alpha_composite(Image.composite(sh, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask))

    doc = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dd = ImageDraw.Draw(doc)
    dd.rounded_rectangle([x0, y0, x1, y1], radius=S * 0.028, fill=DOC_WHITE + (255,))
    # 文档标题行（粗）+ 正文行（细）
    dd.rounded_rectangle([x0 + S * 0.065, y0 + S * 0.10, x0 + S * 0.065 + S * 0.22, y0 + S * 0.10 + S * 0.028],
                         radius=S * 0.014, fill=LINE_GRAY + (255,))
    for i in range(3):
        yy = y0 + S * (0.185 + 0.075 * i)
        ww = S * (0.30 if i < 2 else 0.20)
        dd.rounded_rectangle([x0 + S * 0.065, yy, x0 + S * 0.065 + ww, yy + S * 0.02],
                             radius=S * 0.01, fill=LINE_GRAY + (255,))
    img.alpha_composite(Image.composite(doc, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask))

    # ---- 青色转换箭头（文档右侧，向右 = 转换输出） ----
    ar = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ad = ImageDraw.Draw(ar)
    cx, cy = S * 0.80, S * 0.455
    w = S * 0.052
    # 箭杆 + 圆头端点
    ad.line([(cx - S * 0.13, cy), (cx + S * 0.07, cy)], fill=ARROW + (255,), width=int(w))
    ad.ellipse([cx - S * 0.13 - w / 2, cy - w / 2, cx - S * 0.13 + w / 2, cy + w / 2], fill=ARROW + (255,))
    # 三角箭头
    ad.polygon([(cx + S * 0.15, cy), (cx - S * 0.005, cy - S * 0.082), (cx - S * 0.005, cy + S * 0.082)],
               fill=ARROW + (255,))
    img.alpha_composite(Image.composite(ar, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask))

    # ---- 外圈细边框 ----
    rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(rim).rounded_rectangle([m, m, S - m, S - m], radius=r,
                                          outline=RIM + (170,), width=max(2, int(S * 0.010)))
    img.alpha_composite(Image.composite(rim, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask))

    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    big = draw_icon(RENDER)
    img = big.resize((SIZE, SIZE), Image.LANCZOS)

    png_path = os.path.join(OUT_DIR, "LibreOfficeTransfer_512.png")
    img.save(png_path)
    print("saved", png_path)

    sizes = [16, 24, 32, 48, 64, 128, 256]
    for s in sizes:
        img.resize((s, s), Image.LANCZOS).save(os.path.join(OUT_DIR, f"LibreOfficeTransfer_{s}.png"))
    ico_path = os.path.join(OUT_DIR, "LibreOfficeTransfer.ico")
    img.save(ico_path, sizes=[(s, s) for s in sizes])
    print("saved", ico_path)


if __name__ == "__main__":
    main()
