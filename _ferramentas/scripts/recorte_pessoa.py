"""Máscara da pessoa quadro a quadro, no tempo da sequência (para texto passar atrás da pessoa).

Uso: python recorte_pessoa.py <pasta do vídeo> [--modelo u2net_human_seg]
Lê:   estado (cortes.segmentos; hoje só 1 segmento), _CLAUDE/midia/*_30fps.mp4 (já SDR, mesma cor do normalizar).
Grava: _CLAUDE/motion/recorte/mascara.mkv  (cinza 1080×1920, 30 fps, FFV1, sem perda; branco = pessoa)
Modelo: rembg (~/.rembg/models), só a máscara. Câmera precisa ficar parada 1,0× (a máscara é do quadro original).
"""
import sys, os, glob, subprocess, argparse
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import estado
from tempo import s2f

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--modelo", default="u2net_human_seg")
a = ap.parse_args()

d = estado.ler(a.pasta)
segs = d["cortes"]["segmentos"]
midia = glob.glob(os.path.join(a.pasta, "_CLAUDE", "midia", "*_30fps.mp4"))[0]
out = os.path.join(a.pasta, "_CLAUDE", "motion", "recorte")
os.makedirs(out, exist_ok=True)

from rembg import new_session, remove
sess = new_session(a.modelo)

W, H = 1080, 1920
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "30",
                        "-i", "-", "-c:v", "ffv1", "-pix_fmt", "gray", os.path.join(out, "mascara.mkv")], stdin=subprocess.PIPE)
n = 0
for s in segs:
    f0, f1 = s2f(s["inicio"]), s2f(s["fim"])
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", midia, "-vf", f"trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        img = Image.frombuffer("RGB", (W, H), buf)
        m = remove(img, session=sess, only_mask=True)
        enc.stdin.write(np.asarray(m.convert("L"), dtype=np.uint8).tobytes())
        n += 1
        if n % 50 == 0:
            print(n, flush=True)
    dec.wait()
enc.stdin.close()
enc.wait()
print(f"{n} quadros → {out}\\mascara.mkv")
