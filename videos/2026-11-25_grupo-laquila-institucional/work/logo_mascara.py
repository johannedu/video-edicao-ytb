"""Gera máscaras (branco + transparência) da logo dourada a partir do JPG pequeno.
Uso: python logo_mascara.py <logo.jpg> <pasta de saída>"""
import sys
import numpy as np
from PIL import Image, ImageFilter

src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
K = 8
def mascara(box, nome):
    c = im.crop(box)
    c = c.resize((c.width * K, c.height * K), Image.LANCZOS).filter(ImageFilter.GaussianBlur(4.5))
    a = np.asarray(c).astype(float)
    ouro = a[..., 0] - a[..., 2]                      # dourado: muito vermelho, pouco azul
    alfa = np.clip((ouro - 88) / 18, 0, 1)
    rgba = np.zeros((c.height, c.width, 4), np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = (alfa * 255).astype(np.uint8)
    Image.fromarray(rgba).save(f"{out}/{nome}.png")
    print(nome, c.size)
mascara((38, 38, 112, 84), "aguia")
mascara((33, 38, 117, 111), "logo_completa")


