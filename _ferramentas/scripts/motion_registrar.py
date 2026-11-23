"""Confere o render da camada de motion e registra no estado (recusa o que não bater).

Uso: python motion_registrar.py <pasta do vídeo> <render.mov relativo à pasta> [--eventos _CLAUDE/motion/eventos.json]
Confere: 1080×1920, 30 fps, canal alfa (pix_fmt com 'a'), número de frames = (último fim + segurar_fim) × 30 (±1),
         e se um quadro de palco 1 tem transparência de verdade (pixel do canto com alfa 0).
Grava: motions.render {arquivo, versao, frames, alfa}, motions.eventos (caminho), status 'construido' nos itens.
"""
import sys, os, json, subprocess, argparse, re
sys.path.insert(0, os.path.dirname(__file__))
from tempo import s2f
import estado

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("render")
ap.add_argument("--eventos", default="_CLAUDE/motion/eventos.json")
a = ap.parse_args()
d = estado.ler(a.pasta)
arq = os.path.join(a.pasta, a.render)
p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                                "stream=width,height,pix_fmt,r_frame_rate,nb_read_frames,codec_name", "-of", "json", arq],
                               capture_output=True, text=True, check=True).stdout)["streams"][0]
itens = d["motions"]["itens"]
seg = float(d["motions"]["plano"].get("segurar_fim", 0) or 0)
esperado = s2f(max(i["fim"] for i in itens) + seg)
erros = []
if (p["width"], p["height"]) != (1080, 1920):
    erros.append(f"resolução {p['width']}×{p['height']}")
if p["r_frame_rate"] not in ("30/1", "30000/1000"):
    erros.append(f"fps {p['r_frame_rate']}")
alfa = "a" in p["pix_fmt"].replace("yuv", "").replace("rgb", "r") or p["pix_fmt"].startswith(("yuva", "rgba", "argb", "bgra", "gbrap"))
if not alfa:
    erros.append(f"sem alfa ({p['pix_fmt']})")
n = int(p.get("nb_read_frames", 0))
if abs(n - esperado) > 1:
    erros.append(f"{n} frames, esperado {esperado}")
# transparência real num instante de palco 1 (canto superior esquerdo deve ser transparente)
p1 = next((i for i in itens if str(i.get("palco")) == "1"), None)
if p1 and alfa:
    t = (p1["inicio"] + p1["fim"]) / 2
    px = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", arq, "-frames:v", "1", "-vf", "crop=4:4:0:0,format=rgba",
                         "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    if px and px[3] != 0:
        erros.append(f"canto não transparente em {t:.2f}s (alfa {px[3]})")
if erros:
    raise SystemExit("RECUSADO: " + "; ".join(erros))
m = re.search(r"_v(\d+)\.", a.render)
d["motions"]["render"] = {"arquivo": a.render.replace("\\", "/"), "versao": int(m.group(1)) if m else 1, "frames": n,
                          "codec": p["codec_name"], "pix_fmt": p["pix_fmt"]}
d["motions"]["eventos"] = a.eventos
for i in itens:
    if i.get("status") == "aprovado":
        i["status"] = "construido"
estado.gravar(a.pasta, d)
print(f"ok: {a.render} · {n} frames · {p['codec_name']} {p['pix_fmt']} · registrado")
