"""Detecta o rosto no vídeo normalizado e guarda em cache (rodar uma vez por vídeo).

Uso: python rosto.py <pasta do vídeo> [--passo 3]
Detector: o OpenCV 5 instalado não traz mais o Haar; o YuNet precisa do modelo .onnx (download, pedir antes).
Sem modelo: --fixo cx,cy,tam (medido numa grade de quadros; serve quando a pessoa fica sentada no lugar). A cada --passo quadros, em 540 px de largura,
pega o maior rosto; interpola os quadros sem detecção e suaviza (média móvel de ~0,5 s) para não tremer.
Grava _CLAUDE/camera/rosto.json: {"fps":30,"w":1080,"h":1920,"cx":[...],"cy":[...],"tam":[...]} por quadro do
arquivo normalizado (coordenadas em pixels do quadro cheio). cy é o centro do rosto (olhos ≈ cy − 0,12·tam).
"""
import sys, os, json, argparse
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(__file__))
import estado

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--passo", type=int, default=3)
ap.add_argument("--fixo", help="cx,cy,tam em pixels do quadro cheio")
a = ap.parse_args()
d = estado.ler(a.pasta)
if a.fixo:
    cx0, cy0, tm0 = (float(v) for v in a.fixo.split(","))
    cap0 = cv2.VideoCapture(os.path.join(a.pasta, d["midia"]["normalizado"]))
    n0 = int(cap0.get(cv2.CAP_PROP_FRAME_COUNT))
    od = os.path.join(a.pasta, "_CLAUDE", "camera"); os.makedirs(od, exist_ok=True)
    json.dump({"fps": 30, "w": int(cap0.get(3)), "h": int(cap0.get(4)), "modo": "fixo", "cx": [cx0] * n0, "cy": [cy0] * n0, "tam": [tm0] * n0},
              open(os.path.join(od, "rosto.json"), "w"))
    raise SystemExit(f"rosto fixo em ({cx0:.0f}, {cy0:.0f}), {tm0:.0f}px, {n0} quadros")
cap = cv2.VideoCapture(os.path.join(a.pasta, d["midia"]["normalizado"]))
W, H = int(cap.get(3)), int(cap.get(4))
casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
esc = 540 / W
det, i = {}, 0
while True:
    ok, f = cap.read()
    if not ok:
        break
    if i % a.passo == 0:
        g = cv2.cvtColor(cv2.resize(f, None, fx=esc, fy=esc), cv2.COLOR_BGR2GRAY)
        fs = casc.detectMultiScale(g, scaleFactor=1.1, minNeighbors=6, minSize=(40, 40))
        if len(fs):
            x, y, w, h = max(fs, key=lambda r: r[2] * r[3])
            det[i] = ((x + w / 2) / esc, (y + h / 2) / esc, w / esc)
    i += 1
n = i
if not det:
    raise SystemExit("ERRO: nenhum rosto detectado")
ks = np.array(sorted(det))
cx = np.interp(np.arange(n), ks, [det[k][0] for k in ks])
cy = np.interp(np.arange(n), ks, [det[k][1] for k in ks])
tm = np.interp(np.arange(n), ks, [det[k][2] for k in ks])
# descarta saltos absurdos (falso positivo) antes de suavizar
med_x, med_y = np.median(cx), np.median(cy)
ruim = (np.abs(cx - med_x) > W * 0.3) | (np.abs(cy - med_y) > H * 0.2)
if ruim.any():
    bons = np.where(~ruim)[0]
    cx = np.interp(np.arange(n), bons, cx[bons]); cy = np.interp(np.arange(n), bons, cy[bons]); tm = np.interp(np.arange(n), bons, tm[bons])
k = 15
ker = np.ones(k) / k
suav = lambda v: np.convolve(np.pad(v, k // 2, mode="edge"), ker, mode="valid")[:n]
cx, cy, tm = suav(cx), suav(cy), suav(tm)
od = os.path.join(a.pasta, "_CLAUDE", "camera")
os.makedirs(od, exist_ok=True)
json.dump({"fps": 30, "w": W, "h": H, "cx": [round(v, 1) for v in cx], "cy": [round(v, 1) for v in cy], "tam": [round(v, 1) for v in tm]},
          open(os.path.join(od, "rosto.json"), "w"))
print(f"rosto: {len(det)} detecções em {n} quadros · centro mediano ({np.median(cx):.0f}, {np.median(cy):.0f}) · tamanho {np.median(tm):.0f}px")
