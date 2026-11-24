"""Calcula a câmera quadro a quadro (escala e posição) e renderiza a câmera já enquadrada na sequência.

Uso: python camera_calc.py <pasta do vídeo> [--so_calcular]
Lê:  estado (cortes, motions.itens), _CLAUDE/camera/rosto.json, _CLAUDE/camera/movimentos.json:
  {"aberto":1.0, "fechado":1.2, "push":0.04, "olhos_y":0.35, "split_escala":1.15, "split_alvo_y":680,
   "movs":[{"id":"cam01","tipo":"punch","tempo":24.0,"alvo":1.10},
           {"id":"cam02","tipo":"acelera","ate":1.9,"dur":0.22,"forca":0.12},
           {"id":"cam03","tipo":"chega","desde":6.9,"dir":"baixo","dur":0.5},
           {"id":"cam04","tipo":"sobe","de":6.9,"ate":9.6,"dy":-50}]}
Base: cada segmento alterna aberto/fechado (o primeiro abre aberto) com aproximação lenta (push) por baixo;
o rosto vai para x=centro, y=olhos_y·altura. Tela dividida (palco 2): escala split_escala com o rosto em split_alvo_y
(o montar.py recorta 1080×960 a partir de camera.dividida_y e põe na metade de baixo).
Movimentos multiplicam a escala / somam deslocamento. Toda posição é limitada para nunca mostrar a borda.
Avisos: corte com mudança de escala < 5% (fora de tela cheia).
Grava: _CLAUDE/camera/quadros.json (s, tx, ty por quadro), eventos_camera.json, render _CLAUDE/camera/camera_vNN.mp4
(1080×1920, só vídeo, duração da sequência) e camera.render no estado.
"""
import sys, os, json, re, argparse, subprocess
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(__file__))
from tempo import s2f, f2s, tc, FPS
import estado

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--so_calcular", action="store_true")
a = ap.parse_args()
d = estado.ler(a.pasta)
cd = os.path.join(a.pasta, "_CLAUDE", "camera")
cfg = json.load(open(os.path.join(cd, "movimentos.json"), encoding="utf-8"))
ro = json.load(open(os.path.join(cd, "rosto.json")))
W, H = ro["w"], ro["h"]
itens = d.get("motions", {}).get("itens", [])
segs = d["cortes"]["segmentos"]

def ease_out_expo(p): return 1 - 2 ** (-10 * p) if p < 1 else 1.0
def power4_in(p): return p ** 4
def power2_out(p): return 1 - (1 - p) ** 2
def smooth(p): return p * p * (3 - 2 * p)

def item_em(t, palco):
    for it in itens:
        if str(it.get("palco")) == palco and it["inicio"] - 1e-6 <= t < it["fim"]:
            return it
    return None

# mapa quadro da sequência -> (segmento, quadro de origem)
qs = []
for k, s in enumerate(segs):
    f0, f1 = s2f(s["inicio"]), s2f(s["fim"])
    for f in range(f0, f1):
        qs.append((k, f, (f - f0) / max(1, f1 - f0 - 1)))
N = len(qs)
plano_atual = cfg["aberto"]
seg_ini = {}
for i, (k, f, u) in enumerate(qs):
    seg_ini.setdefault(k, i)

out, avisos = [], []
for i, (k, f, u) in enumerate(qs):
    t = f2s(i)
    fx, fy = ro["cx"][min(f, len(ro["cx"]) - 1)], ro["cy"][min(f, len(ro["cy"]) - 1)]
    div = item_em(t, "2")
    if cfg.get("planos"):
        # perfil que troca plano por bloco (ex.: minimalista): [{"de": seg, "plano": "fechado"|"aberto"|escala}, ...]
        for pl in cfg["planos"]:
            if t >= pl["de"] - 1e-6:
                v = pl["plano"]
                plano_atual = cfg[v] if isinstance(v, str) else float(v)
    elif i == seg_ini[k]:
        # plano do corte: escolhido pelo lugar onde a câmera de fato terminou (o corte sempre muda de plano)
        ult = out[-1][0] if out else 0
        if div:
            lo, hi = cfg["split_escala"] - 0.07, cfg["split_escala"] + 0.08
        else:
            lo, hi = cfg["aberto"], cfg["fechado"]
        if k == 0:  # "comeca": "fechado" (perfil organico) abre o gancho com o rosto grande; padrão: aberto
            plano_atual = hi if (cfg.get("comeca") == "fechado" and not div) else lo
        else:
            plano_atual = lo if ult >= (lo + hi) / 2 else hi
    s = plano_atual * (1 + cfg["push"] * (0.5 if div else 1) * u)
    if cfg.get("deriva"):
        # câmera sempre viva (pedido 23/11): zoom lento por take, alternando aproxima/afasta a cada corte;
        # quantidade = vel × duração do take, limitada a "max"; curva suave nas pontas
        dv = cfg["deriva"]
        dur = (s2f(segs[k]["fim"]) - s2f(segs[k]["inicio"])) / FPS
        amp = min(dv["max"], dv["vel"] * dur)
        p = smooth(u) if dv.get("suave", True) else u
        s *= 1 + amp * (p if k % 2 == 0 else 1 - p)
    alvo_y = cfg["split_alvo_y"] if div else cfg["olhos_y"] * H
    dy = 0.0
    for m in cfg["movs"]:
        if m["tipo"] == "punch":
            t0 = m["tempo"]
            ks = qs[s2f(t0)][0] if s2f(t0) < N else None
            if t >= t0 and k == ks:
                s *= 1 + (m["alvo"] - 1) * power2_out(min(1, (t - t0) / (m.get("dur", 5 / 30))))
        elif m["tipo"] == "acelera":
            if m["ate"] - m["dur"] <= t < m["ate"]:
                s *= 1 + m["forca"] * power4_in((t - (m["ate"] - m["dur"])) / m["dur"])
        elif m["tipo"] == "chega":
            if m["desde"] <= t < m["desde"] + m["dur"]:
                p = 1 - ease_out_expo((t - m["desde"]) / m["dur"])
                s *= 1 + 0.06 * p
                dy += (90 if m["dir"] == "baixo" else -90) * p
        elif m["tipo"] == "zoom_entrada":
            # zoom brusco de abertura (pedido 24/11, hooks do 4x4x4): começa em escala absoluta "de" (aberto)
            # e chega rápido no plano do momento, expo.out em "dur" s
            t0 = m.get("tempo", 0.0)
            if t0 <= t < t0 + m["dur"]:
                s = m["de"] + (s - m["de"]) * ease_out_expo((t - t0) / m["dur"])
        elif m["tipo"] == "sobe":
            if m["de"] <= t < m["ate"]:
                r = 0.35
                p = min(1, (t - m["de"]) / r, (m["ate"] - t) / r)
                dy += m["dy"] * smooth(max(0, p))
    tx = W / 2 - s * fx
    ty = alvo_y - s * fy + dy
    tx = min(0, max(W - s * W, tx))
    ty = min(0, max(H - s * H, ty))
    out.append((round(s, 5), round(tx, 2), round(ty, 2)))

# avisos: corte sem mudança de plano (fora de tela cheia)
for k in range(1, len(segs) if not cfg.get("planos") else 1):  # com "planos", corte no mesmo plano é de propósito
    i = seg_ini[k]
    if item_em(f2s(i), "3") or item_em(f2s(i - 1), "3"):
        continue
    s0, s1 = out[i - 1][0], out[i][0]
    if abs(s1 / s0 - 1) < 0.05:
        avisos.append(f"corte {tc(f2s(i))} ({segs[k]['id']}): escala {s0:.3f}→{s1:.3f} muda menos de 5%")

json.dump({"fps": FPS, "quadros": out}, open(os.path.join(cd, "quadros.json"), "w"))
ev = []
for m in cfg["movs"]:
    t = m.get("tempo", m.get("ate", m.get("desde", m.get("de"))))
    if m["tipo"] in ("punch", "acelera", "chega", "zoom_entrada"):
        ev.append({"id": m["id"], "tipo": m["tipo"], "tempo": t, "forca": "media" if m["tipo"] not in ("chega", "zoom_entrada") else "forte",
                   "descricao": {"punch": "punch seco na palavra", "acelera": "câmera acelera para dentro até o corte",
                                 "chega": f"câmera chega de {m.get('dir', '')} e freia",
                                 "zoom_entrada": "zoom brusco de abertura, de longe até o rosto"}[m["tipo"]]})
json.dump(ev, open(os.path.join(cd, "eventos_camera.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{N} quadros calculados · {len(cfg['movs'])} movimentos · escala {min(o[0] for o in out):.3f}–{max(o[0] for o in out):.3f}")
print("Avisos: " + ("\n  " + "\n  ".join(avisos) if avisos else "nenhum"))
if a.so_calcular:
    sys.exit(0)

# render: lê a origem por segmento, aplica a transformação e grava (Lanczos para o zoom não borrar)
vs = [int(m.group(1)) for x in os.listdir(cd) if (m := re.match(r"camera_v(\d+)\.mp4$", x))]
saida = os.path.join(cd, f"camera_v{max(vs + [0]) + 1:02d}.mp4")
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p", saida], stdin=subprocess.PIPE)
cap = cv2.VideoCapture(os.path.join(a.pasta, d["midia"]["normalizado"]))
atual = -1
for i, (k, f, u) in enumerate(qs):
    if f != atual + 1:
        cap.set(cv2.CAP_PROP_POS_FRAMES, f)
    ok, fr = cap.read()
    atual = f
    if not ok:
        raise SystemExit(f"ERRO lendo quadro {f}")
    s, tx, ty = out[i]
    M = np.float32([[s, 0, tx], [0, s, ty]])
    enc.stdin.write(cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).tobytes())
enc.stdin.close()
enc.wait()
m = re.search(r"_v(\d+)", saida)
d = estado.ler(a.pasta)
d.setdefault("camera", {})["render"] = {"arquivo": os.path.relpath(saida, a.pasta).replace("\\", "/"), "versao": int(m.group(1)), "quadros": N}
d["camera"]["movimentos"] = cfg["movs"]
d["camera"]["parametros"] = {k: v for k, v in cfg.items() if k != "movs"}
estado.gravar(a.pasta, d)
print(f"ok: {saida}")
