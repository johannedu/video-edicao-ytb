"""Extrai quadros + máscara da pessoa (rembg) dos primeiros N quadros do segmento do hook 1."""
import sys, os, subprocess
import numpy as np
from PIL import Image
from rembg import new_session, remove

SRC, INI, N, OUT = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
sess = new_session("u2net_human_seg")
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(INI), "-i", SRC, "-frames:v", str(N),
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
for i in range(N):
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    img = Image.frombuffer("RGB", (W, H), buf)
    img.save(os.path.join(OUT, f"q{i:03d}.png"))
    m = remove(img, session=sess, only_mask=True)
    m.convert("L").save(os.path.join(OUT, f"m{i:03d}.png"))
    if i % 10 == 0:
        print(i, flush=True)
print("ok")
