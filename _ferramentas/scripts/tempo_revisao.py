"""Converte um tempo citado no vídeo de revisão para o tempo do arquivo de origem (e diz o segmento e a frase).

Uso: python tempo_revisao.py <pasta do vídeo> <tempo> [--render <nome sem .mp4>]
  <tempo>  como Johann escreve: 0:23,5 · 23,5 · 1:02
  --render qual vídeo de revisão foi citado (padrão: o mais recente em _CLAUDE/renders/)
Saída: segmento, tempo na origem, as palavras em volta (da transcrição) e o ponto de corte mais próximo.
"""
import sys, os, json, glob, argparse
sys.path.insert(0, os.path.dirname(__file__))
from tempo import parse, tc

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("tempo")
ap.add_argument("--render")
a = ap.parse_args()
rd = os.path.join(a.pasta, "_CLAUDE", "renders")
if a.render:
    mp = os.path.join(rd, a.render + ".json")
else:
    mp = max(glob.glob(os.path.join(rd, "*.json")), key=os.path.getmtime)
m = json.load(open(mp, encoding="utf-8"))
t = parse(a.tempo)
seg = next((s for s in m["mapa"] if s["seq_ini"] <= t < s["seq_fim"]), m["mapa"][-1])
orig = seg["origem_ini"] + (t - seg["seq_ini"])
pal = json.load(open(os.path.join(a.pasta, "_CLAUDE", "transcricao", "palavras.json"), encoding="utf-8"))
perto = [p for p in pal if p["fim"] >= orig - 1.5 and p["inicio"] <= orig + 1.5 and not p.get("evento")]
cortes = [s["seq_ini"] for s in m["mapa"]][1:] + [s["seq_fim"] for s in m["mapa"]][:-1]
corte = min(cortes, key=lambda c: abs(c - t)) if cortes else None
print(f"render {m['render']} · {tc(t)} na revisão → segmento {seg['id']} · origem {orig:.2f}s ({tc(orig)})")
print("palavras: " + " ".join(("»" if p["inicio"] <= orig <= p["fim"] else "") + p["texto"] for p in perto))
if corte is not None:
    print(f"corte mais próximo na revisão: {tc(corte)} ({abs(corte - t):.2f}s)")
