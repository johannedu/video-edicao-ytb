"""Folha de quadros-chave das animações já compostas sobre a câmera (para conferir no chat).

Uso: python motion_folha.py <pasta do vídeo> <video composto.mp4> [--por_item 2]
Para cada item do plano tira --por_item quadros (no meio e perto do ápice = último gatilho + 0,3 s) do vídeo
já montado (montar.py, que compõe a camada com alfa sobre a câmera — compor direto do MOV com -ss saiu vazio),
rotula com o id e o tempo e junta numa grade. Saída: _CLAUDE/motion/folha_vNN.jpg
"""
import sys, os, re, subprocess, argparse, tempfile, shutil
sys.path.insert(0, os.path.dirname(__file__))
from tempo import tc
import estado

FONTE = "C\\:/Windows/Fonts/arialbd.ttf"
ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("video")
ap.add_argument("--por_item", type=int, default=2)
a = ap.parse_args()
d = estado.ler(a.pasta)
tmp = tempfile.mkdtemp(prefix="folha_")
quadros = []
for it in d["motions"]["itens"]:
    gat = [g["tempo"] for g in it.get("gatilhos", [])]
    ts = [(it["inicio"] + it["fim"]) / 2]
    if a.por_item > 1:
        ts.append(min(it["fim"] - 0.15, (max(gat) if gat else it["fim"]) + 0.3))
    for t in sorted(set(round(x, 2) for x in ts))[: a.por_item]:
        out = os.path.join(tmp, f"q{len(quadros):03d}.png")
        rot = f"{it['id']}  {tc(t)}".replace(":", "\\:").replace(",", "\\,")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1", "-vf",
                        f"scale=360:640,drawtext=fontfile='{FONTE}':fontsize=22:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=6:x=10:y=h-th-12:text='{rot}'",
                        out], check=True)
        quadros.append(out)
cols = 6
rows = (len(quadros) + cols - 1) // cols
md = os.path.join(a.pasta, "_CLAUDE", "motion")
vs = [int(m.group(1)) for f in os.listdir(md) if (m := re.match(r"folha_v(\d+)\.jpg$", f))]
saida = os.path.join(md, f"folha_v{max(vs + [0]) + 1:02d}.jpg")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(tmp, "q%03d.png"),
                "-vf", f"tile={cols}x{rows}:padding=6:color=0x222222", "-frames:v", "1", "-q:v", "3", saida], check=True)
shutil.rmtree(tmp, ignore_errors=True)
print(f"folha: {saida} ({len(quadros)} quadros)")
