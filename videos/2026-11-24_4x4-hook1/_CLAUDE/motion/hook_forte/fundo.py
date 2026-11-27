"""Fundo preto quadriculado iluminado (como .mn-branco do perfil organico), luz em azul #0150F0."""
import sys
import numpy as np
from PIL import Image
W, H = 1080, 1920
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
img = np.full((H, W, 3), 6, np.float32)
# grade 72 px, linhas 1,5 px, branco 11%, some nas bordas (elipse 75%x60% em 50%,42%)
gx = ((x - 36) % 72) < 1.5
gy = ((y - 24) % 72) < 1.5
grade = (gx | gy).astype(np.float32) * 0.11
r = np.sqrt(((x - 540) / (0.75 * W)) ** 2 + ((y - 0.42 * H) / (0.60 * H)) ** 2)
mask = np.clip((1 - r) / (1 - 0.35), 0, 1)
mask = np.where(r < 0.35, 1, mask)
img += (255 - img) * (grade * mask)[..., None]
# luz azul do alto (elipse 70%x45% em 50%,30%)
r2 = np.sqrt(((x - 540) / (0.70 * W)) ** 2 + ((y - 0.30 * H) / (0.45 * H)) ** 2)
a = np.interp(r2, [0, 0.45, 0.75], [0.30, 0.09, 0.0])
azul = np.array([1, 80, 240], np.float32)
img = img * (1 - a[..., None]) + azul * a[..., None]
# vinheta
r3 = np.sqrt(((x - 540) / (1.2 * W)) ** 2 + ((y - 960) / (0.9 * H)) ** 2)
v = np.interp(r3, [0, 0.55, 1.0], [0, 0, 0.75])
img = img * (1 - v[..., None])
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(sys.argv[1])
