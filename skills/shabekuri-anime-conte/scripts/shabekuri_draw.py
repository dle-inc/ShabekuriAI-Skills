"""しゃべくりAI用 背景描画ヘルパー（PIL）
太い黒フチ＋ベタ塗りのアニメ風背景、集中線、縦書き文字（ー〜回転対応）、ボードを描く。
日本語フォントが必要。見つからないときは Noto Sans JP などのフォントファイルを用意し、
/mnt/data（ChatGPT）か作業フォルダーに置く。
"""
import glob
import math
import random
from PIL import Image, ImageDraw, ImageFont

K = (27, 27, 38)  # 線の色 #1b1b26

def find_font():
    for p in glob.glob('/usr/share/fonts/**/NotoSansCJK-Black.ttc', recursive=True) + \
             glob.glob('/usr/share/fonts/**/NotoSansCJK-Bold.ttc', recursive=True) + \
             glob.glob('/mnt/data/*.ttf') + glob.glob('/mnt/data/*.otf') + \
             glob.glob('*.ttf') + glob.glob('*.otf'):
        return p
    raise FileNotFoundError('日本語フォントが見つかりません。フォントファイルをアップロードしてください')

FONT = None

def font(size):
    global FONT
    FONT = FONT or find_font()
    return ImageFont.truetype(FONT, size)

def canvas(w=1920, h=1080, bg=(250, 240, 220)):
    """通常カットは1920x1080、寄せて使う背景は3200x1800。"""
    im = Image.new('RGB', (w, h), bg)
    return im, ImageDraw.Draw(im)

def S(im):
    """1920基準の座標を実サイズに換算する倍率"""
    return im.width / 1920

def poly(d, pts, fill, sw=8):
    """太い黒フチ付きの多角形"""
    d.polygon(pts, fill=fill, outline=K, width=sw)

def rect(d, x0, y0, x1, y1, fill, sw=8, r=0):
    if r:
        d.rounded_rectangle((x0, y0, x1, y1), radius=r, fill=fill, outline=K, width=sw)
    else:
        d.rectangle((x0, y0, x1, y1), fill=fill, outline=K, width=sw)

def txt(d, s, x, y, size, fill=(255, 255, 255), stroke=K, sw=10, anchor='mm'):
    """フチ付き文字（中央基準）"""
    d.text((x, y), s, font=font(size), fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)

def vtxt(im, s, x, y0, size, fill=(255, 255, 255), stroke=K, sw=12, step=1.0):
    """縦書き。'ー〜'は90度回転させる（回転しないと横棒のまま）。
    複数列にするときは、最初のフレーズを右の列に置く（右から読む）。"""
    d = ImageDraw.Draw(im)
    for i, ch in enumerate(s):
        y = y0 + i * size * step
        if ch in 'ー〜～-':
            pad = sw * 2
            tile = Image.new('RGBA', (size + pad * 2, size + pad * 2), (0, 0, 0, 0))
            ImageDraw.Draw(tile).text((tile.width / 2, tile.height / 2), ch, font=font(size), fill=fill,
                                      stroke_width=sw, stroke_fill=stroke, anchor='mm')
            tile = tile.rotate(-90, expand=False)
            im.paste(tile, (int(x - tile.width / 2), int(y - tile.height / 2)), tile)
        else:
            d.text((x, y), ch, font=font(size), fill=fill, stroke_width=sw, stroke_fill=stroke, anchor='mm')

def focus_lines(im, cx=None, cy=None, n=90, inner=0.28, color=K, bg=(255, 255, 255)):
    """インパクト用の集中線。中心(cx,cy)から外へ向かう細い三角形を並べる。"""
    d = ImageDraw.Draw(im)
    w, h = im.size
    cx = w / 2 if cx is None else cx
    cy = h / 2 if cy is None else cy
    d.rectangle((0, 0, w, h), fill=bg)
    R = math.hypot(w, h)
    r0 = min(w, h) * inner
    rnd = random.Random(7)
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.02, 0.02)
        da = rnd.uniform(0.006, 0.018)
        r1 = r0 * rnd.uniform(0.85, 1.25)
        p1 = (cx + r1 * math.cos(a), cy + r1 * math.sin(a))
        p2 = (cx + R * math.cos(a - da), cy + R * math.sin(a - da))
        p3 = (cx + R * math.cos(a + da), cy + R * math.sin(a + da))
        d.polygon([p1, p2, p3], fill=color)

def board(d, x0, y0, x1, y1, title, lines, color=(255, 255, 255), head=(230, 70, 60)):
    """説明用ボード：見出し帯＋本文行。"""
    rect(d, x0, y0, x1, y1, color, sw=10, r=28)
    rect(d, x0, y0, x1, y0 + 130, head, sw=10, r=28)
    txt(d, title, (x0 + x1) / 2, y0 + 66, 72)
    for i, s in enumerate(lines):
        txt(d, s, (x0 + x1) / 2, y0 + 230 + i * 110, 64, fill=K, stroke=(255, 255, 255), sw=6)

def save(im, path):
    im.save(path, 'PNG', optimize=True)
    return path

if __name__ == '__main__':
    # 動作確認：インパクトカット
    im, d = canvas()
    focus_lines(im, cx=1300, cy=520, bg=(255, 220, 60))
    vtxt(im, 'ガーン', 380, 220, 200, fill=(255, 255, 255))
    vtxt(im, 'まさか', 640, 220, 150, fill=(230, 60, 60))
    save(im, 'impact_test.png')
