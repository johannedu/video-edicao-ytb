"""Junta cenas prontas (b-roll, uma por arquivo) num vídeo só, com transições desenhadas e zoom lento em cada cena.

Uso: python broll_transicoes.py <pasta do vídeo> [--previa]
Lê:  _CLAUDE/broll/cenas.json
     {"cenas": [{"arquivo": "Brutos/x.mp4", "ini": 0.0, "fim": 6.9, "ganho_db": 3.9, "zoom": [1.0, 1.06]}, ...],
      "transicoes": [{"tipo": "whip_h" | "whip_v" | "zoom" | "glitch" | "flash_neg", "quadros": 4}, ...]}  (n-1 transições)
Grava: _CLAUDE/midia/<projeto>_montado_30fps.mp4 (1080×1920, 30 fps, áudio das cenas com o ganho de cada uma)
       e _CLAUDE/broll/mapa.json (início de cada cena no vídeo montado, para remapear a transcrição).
As transições não sobrepõem as cenas: usam os últimos N quadros da cena A e os primeiros N da B (o áudio segue
contínuo, só emendado). Tipos:
- whip_h / whip_v: chicote — A sai deslizando com desfoque de movimento, B chega do outro lado e freia;
- zoom: A acelera para dentro (até 1,7×) com desfoque, B chega de 1,5× assentando em 1,0;
- glitch: separação RGB + tremida + faixas deslocadas, mais forte no corte;
- flash_neg: 1 quadro negativo de cada lado do corte + soco de escala.
Criado em 26/11 (criativo 1, cenas geradas em 720p 24 fps).
"""
import sys, os, json, subprocess, argparse
import numpy as np
import cv2

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--previa", action="store_true", help="540×960 rápido")
a = ap.parse_args()

W, H = (540, 960) if a.previa else (1080, 1920)
FPS = 30
cfg = json.load(open(os.path.join(a.pasta, "_CLAUDE", "broll", "cenas.json"), encoding="utf-8"))
cenas, trans = cfg["cenas"], cfg["transicoes"]
proj = json.load(open(os.path.join(a.pasta, "_CLAUDE", "projeto.json"), encoding="utf-8"))["projeto"]


def ease_in(x):  # power3.in
    return x ** 3


def ease_out(x):  # expo.out
    return 1 - 2 ** (-10 * x) if x < 1 else 1.0


def carrega(c):
    cap = cv2.VideoCapture(os.path.join(a.pasta, c["arquivo"]))
    fps = cap.get(cv2.CAP_PROP_FPS)
    fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(f)
    return fr, fps


def render(src, esc, dx=0.0, dy=0.0):
    """quadro da fonte → W×H com escala esc (≥1, centrada) e deslocamento em fração da tela."""
    h, w = src.shape[:2]
    s = max(W / w, H / h) * esc
    M = np.float32([[s, 0, W / 2 - s * w / 2 + dx * W], [0, s, H / 2 - s * h / 2 + dy * H]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)


def borra(img, kx, ky):
    kx, ky = max(1, int(kx)) | 1, max(1, int(ky)) | 1
    return cv2.blur(img, (kx, ky)) if kx > 1 or ky > 1 else img


def zoom_blur(img, forca):
    """desfoque radial aproximado: média de cópias escaladas."""
    if forca <= 0.002:
        return img
    acc = np.zeros_like(img, dtype=np.float32)
    n = 6
    for i in range(n):
        e = 1 + forca * i / (n - 1)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, e)
        acc += cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return (acc / n).astype(np.uint8)


def glitch(img, f, rng):
    """f 0..1: força. RGB separado, faixas deslocadas, tremida."""
    o = img.copy()
    d = int(28 * f * W / 1080)
    if d:
        o[:, :, 2] = np.roll(img[:, :, 2], d, axis=1)
        o[:, :, 0] = np.roll(img[:, :, 0], -d, axis=1)
    for _ in range(int(7 * f)):
        y0 = rng.integers(0, H - 40)
        hh = rng.integers(12, int(120 * H / 1920) + 13)
        o[y0:y0 + hh] = np.roll(o[y0:y0 + hh], int(rng.integers(-80, 80) * f * W / 1080), axis=1)
    return o


saida = os.path.join(a.pasta, "_CLAUDE", "midia", f"{proj}_montado_30fps.mp4" if not a.previa else f"{proj}_montado_previa.mp4")
os.makedirs(os.path.dirname(saida), exist_ok=True)
tmpv = saida + ".v.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-crf", "14" if not a.previa else "23", "-preset", "medium" if not a.previa else "veryfast",
                        "-pix_fmt", "yuv420p", tmpv], stdin=subprocess.PIPE)

rng = np.random.default_rng(7)
mapa, off = [], 0
for k, c in enumerate(cenas):
    fr, sfps = carrega(c)
    n = round((c["fim"] - c["ini"]) * FPS)
    z0, z1 = c.get("zoom", [1.0, 1.0])
    tin = trans[k - 1] if k > 0 else None
    tout = trans[k] if k < len(trans) else None
    mapa.append({"cena": k + 1, "arquivo": c["arquivo"], "origem_ini": c["ini"], "seq_ini": off / FPS, "quadros": n})
    for i in range(n):
        t = c["ini"] + i / FPS
        src = fr[min(len(fr) - 1, int(t * sfps + 1e-6))]
        esc = z0 + (z1 - z0) * (i / max(1, n - 1))
        dx = dy = 0.0
        pos = None  # ("out", 0..1) nos últimos quadros, ("in", 0..1) nos primeiros
        if tout and i >= n - tout["quadros"]:
            pos, tt, x = "out", tout, (i - (n - tout["quadros"]) + 1) / tout["quadros"]
        elif tin and i < tin["quadros"]:
            pos, tt, x = "in", tin, 1 - i / tin["quadros"]  # 1 no corte → 0 assentado
        tipo = tt["tipo"] if pos else None
        if tipo == "whip_h":
            m = ease_in(x) if pos == "out" else (1 - ease_out(1 - x))
            dx = -0.55 * m if pos == "out" else 0.55 * m
            img = borra(render(src, esc, dx, 0), 260 * m * W / 1080, 1)
        elif tipo == "whip_v":
            m = ease_in(x) if pos == "out" else (1 - ease_out(1 - x))
            dy = -0.45 * m if pos == "out" else 0.45 * m
            img = borra(render(src, esc, 0, dy), 1, 300 * m * H / 1920)
        elif tipo == "zoom":
            m = ease_in(x) if pos == "out" else (1 - ease_out(1 - x))
            e = esc * (1 + 0.7 * m) if pos == "out" else esc * (1 + 0.5 * m)
            img = zoom_blur(render(src, e), 0.22 * m)
        elif tipo == "glitch":
            img = glitch(render(src, esc * (1 + 0.04 * x), (rng.random() - 0.5) * 0.03 * x, (rng.random() - 0.5) * 0.02 * x), x, rng)
        elif tipo == "flash_neg":
            img = render(src, esc * (1 + 0.12 * x ** 2))
            if x > 0.99 or (pos == "in" and i == 0):
                img = 255 - img
        else:
            img = render(src, esc)
        enc.stdin.write(img.tobytes())
    off += n
enc.stdin.close()
enc.wait()

# áudio: cada cena com o seu ganho, fade de 1 quadro nas pontas, emendado
ent, fc = [], []
for k, c in enumerate(cenas):
    ent += ["-i", os.path.join(a.pasta, c["arquivo"])]
    d = mapa[k]["quadros"] / FPS
    fc.append(f"[{k + 1}:a]atrim=start={c['ini']:.5f}:duration={d:.5f},asetpts=PTS-STARTPTS,aresample=48000,"
              f"volume={c.get('ganho_db', 0)}dB,afade=t=in:d=0.02,afade=t=out:st={d - 0.02:.5f}:d=0.02[a{k}]")
fc.append("".join(f"[a{k}]" for k in range(len(cenas))) + f"concat=n={len(cenas)}:v=0:a=1[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, *ent, "-filter_complex", ";".join(fc),
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", saida], check=True)
os.remove(tmpv)
json.dump({"cenas": mapa, "quadros": off, "duracao": off / FPS}, open(os.path.join(a.pasta, "_CLAUDE", "broll", "mapa.json"), "w", encoding="utf-8"), indent=1)
print(f"ok: {saida} · {len(cenas)} cenas · {off} quadros ({off / FPS:.2f} s) · transições: {', '.join(t['tipo'] for t in trans)}")
