#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) — plataforma ferroviária."""
import os
from PIL import Image, ImageDraw, ImageFont
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def fonte(tam, negrito=False):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if negrito else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, tam)
    return ImageFont.load_default()
VAGOES = [("v2.3.1", "14 commits", (92, 77, 30)), ("v2.3.0", "38 commits", (44, 58, 44)),
          ("v2.2.0", "41 commits", (44, 58, 44)), ("v2.1.1", "9 commits", (92, 77, 30))]
def cena(quadro=0):
    img = Image.new("RGB", (820, 460), (32, 38, 31)); d = ImageDraw.Draw(img)
    d.rectangle([36, 28, 784, 118], fill=(20, 26, 20), outline=(200, 180, 90), width=3)
    d.text((410, 42), "RELEASE MANAGER", font=fonte(36, True), fill=(238, 240, 230), anchor="ma")
    d.text((410, 88), "ARA 713 · partida 2.3.1 -> destino 2.4.0 · via release/2.4.x", font=fonte(16), fill=(159, 208, 138), anchor="ma")
    desloc = quadro * 6
    # locomotiva + vagões andando
    x = 60 + desloc
    d.rounded_rectangle([x, 190, x + 150, 300], 14, fill=(140, 47, 27), outline=(200, 180, 90), width=3)
    d.text((x + 75, 222), "2.4.0", font=fonte(30, True), fill=(238, 240, 230), anchor="ma")
    d.text((x + 75, 262), "proxima", font=fonte(15), fill=(238, 240, 230), anchor="ma")
    for i, (v, c, cor) in enumerate(VAGOES):
        vx = x + 166 + i * 142
        if vx > 800: continue
        d.rounded_rectangle([vx, 206, vx + 128, 300], 10, fill=cor, outline=(20, 26, 20), width=3)
        d.text((vx + 64, 232), v, font=fonte(22, True), fill=(238, 240, 230), anchor="ma")
        d.text((vx + 64, 264), c, font=fonte(14), fill=(201, 210, 192), anchor="ma")
    for wx in range(80 + desloc, 800, 128):
        d.ellipse([wx, 302, wx + 26, 328], fill=(17, 17, 17))
    d.line([20, 332, 800, 332], fill=(154, 163, 154), width=5)
    for tx in range(30, 800, 52):
        d.rectangle([tx, 338, tx + 28, 350], fill=(107, 86, 54))
    d.text((410, 392), "6 releases · 224 commits · cadencia mediana 19 dias", font=fonte(18), fill=(201, 210, 192), anchor="ma")
    return img
os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
cena(5).save(os.path.join(RAIZ, "assets", "print.png"))
quadros = [cena(i) for i in range(12)]
quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True, append_images=quadros[1:], duration=140, loop=0)
print("print.png e demo.gif gerados")
