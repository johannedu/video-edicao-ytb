"""Máscara da águia em alta a partir da imagem com transparência.
Opaco = águia dourada; o olho escuro vira furo (mostra o fundo).
Uso: python aguia_alta.py <imagem> <saida.png>"""
import sys
import numpy as np
from PIL import Image

im = Image.open(sys.argv[1]).convert("RGBA")
a = np.asarray(im).astype(float)
alfa = a[..., 3] / 255
claro = np.clip((a[..., 0] - 90) / 60, 0, 1)      # olho escuro (R baixo) → 0
alfa = alfa * claro
ys, xs = np.where(alfa > 0.05)
x0, x1, y0, y1 = max(xs.min() - 6, 0), xs.max() + 7, max(ys.min() - 6, 0), ys.max() + 7
alfa = alfa[y0:y1, x0:x1]
rgba = np.zeros(alfa.shape + (4,), np.uint8)
rgba[..., :3] = 255
rgba[..., 3] = (alfa * 255).astype(np.uint8)
Image.fromarray(rgba).save(sys.argv[2])
print("ok", rgba.shape[1], "x", rgba.shape[0], "proporcao", round(rgba.shape[1] / rgba.shape[0], 3))
