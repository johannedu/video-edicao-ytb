"""Mede, numa referência, onde caem os sons agudos (whoosh, clique, pop) em relação às mudanças na imagem.

Uso: python ref_sons_vs_imagem.py <video> [--fps 30]
Saída: lista de batidas de som (tempo, força) com a maior mudança de imagem por perto e o desvio em frames
(negativo = o som vem ANTES da imagem mudar). No fim, um resumo.

Como funciona: o áudio passa por um passa-alta (3 kHz), que pega bem os efeitos e pouco a voz; uma batida é
uma subida forte de energia nessa faixa. A imagem é comparada quadro a quadro (diferença média em cinza).
É uma medida aproximada: voz com "s" forte pode virar batida falsa. Use junto com o olho.
"""
import subprocess, sys, argparse
import numpy as np
import cv2

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--fps", type=float, default=30.0)
ap.add_argument("--janela", type=float, default=0.5, help="segundos para procurar a mudança de imagem")
a = ap.parse_args()
SR = 16000
hop = int(round(SR / a.fps))

def audio(filtro):
    cmd = ["ffmpeg", "-v", "error", "-i", a.video, "-ac", "1", "-ar", str(SR)]
    if filtro:
        cmd += ["-af", filtro]
    cmd += ["-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32)

def rms(x):
    n = len(x) // hop
    return np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)

hi = rms(audio("highpass=f=3000,highpass=f=3000"))
full = rms(audio(None))
db = 20 * np.log10(hi)
rise = np.diff(db, prepend=db[0])
# subida em 2 quadros
rise2 = db - np.concatenate([[db[0]] * 2, db[:-2]])
med, mad = np.median(rise2), np.median(np.abs(rise2 - np.median(rise2))) + 1e-6
thr = max(med + 4 * mad, np.percentile(rise2, 96), 6.0)
cand = np.where((rise2 > thr) & (db > np.percentile(db, 40)))[0]
onsets = []
for i in cand:
    if onsets and i - onsets[-1] < int(0.15 * a.fps):
        if rise2[i] > rise2[onsets[-1]]:
            onsets[-1] = i
        continue
    onsets.append(i)

cap = cv2.VideoCapture(a.video)
prev, vis = None, []
while True:
    ok, f = cap.read()
    if not ok:
        break
    g = cv2.cvtColor(cv2.resize(f, (90, 160)), cv2.COLOR_BGR2GRAY).astype(np.float32)
    vis.append(0.0 if prev is None else float(np.abs(g - prev).mean()))
    prev = g
vis = np.array(vis)
vmed = np.median(vis)

w = int(a.janela * a.fps)
print(f"{a.video}: {len(onsets)} batidas de som em {len(db)/a.fps:.1f}s ({len(onsets)/(len(db)/a.fps):.2f}/s)")
print("tempo   força_dB  mudança_imagem  desvio_frames")
desvios = []
for i in onsets:
    lo, hi_ = max(0, i - w), min(len(vis), i + w + 1)
    j = lo + int(np.argmax(vis[lo:hi_]))
    forte = vis[j] > max(3 * vmed, 2.0)
    d = i - j
    if forte:
        desvios.append(d)
    print(f"{i/a.fps:6.2f}  {rise2[i]:7.1f}  {vis[j]:7.1f}{' *' if forte else '  '}       {d:+d}")
if desvios:
    d = np.array(desvios)
    print(f"\nResumo: {len(d)} sons perto de mudança forte de imagem (*). Desvio mediano {np.median(d):+.0f} frames; "
          f"antes da imagem: {(d<0).sum()}, junto (±1): {(np.abs(d)<=1).sum()}, depois: {(d>1).sum()}")
