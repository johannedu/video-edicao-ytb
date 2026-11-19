"""Transcrição no tempo da SEQUÊNCIA (o vídeo cortado), para planejar animações.

Uso: python fala_sequencia.py <pasta do vídeo> [--palavras] [--de 0:10 --ate 0:20]
Grava _CLAUDE/mapa/fala_sequencia.txt e imprime:
  uma linha por segmento: [s001] 0:00,0–0:01,9 texto   + "| corte 0:01,9" no fim (tempo exato do corte)
  --palavras: cada palavra com o tempo de início na sequência (palavra@0:03,2) — use com --de/--ate para um trecho
Tempos de sequência pela mesma conta do montar.py (frames exatos por segmento).
"""
import sys, os, json, argparse
sys.path.insert(0, os.path.dirname(__file__))
from tempo import s2f, f2s, tc, parse
import estado

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--palavras", action="store_true")
ap.add_argument("--de")
ap.add_argument("--ate")
a = ap.parse_args()
d = estado.ler(a.pasta)
pal = json.load(open(os.path.join(a.pasta, "_CLAUDE", "transcricao", "palavras.json"), encoding="utf-8"))
de = parse(a.de) if a.de else -1
ate = parse(a.ate) if a.ate else 1e9

linhas, off = [], 0
for s in d["cortes"]["segmentos"]:
    f0, f1 = s2f(s["inicio"]), s2f(s["fim"])
    ini, fim = f2s(off), f2s(off + f1 - f0)
    ws = [p for p in pal if not p.get("evento") and p["inicio"] >= f2s(f0) - 0.02 and p["fim"] <= f2s(f1) + 0.05]
    if fim >= de and ini <= ate:
        if a.palavras:
            txt = " ".join(f"{p['texto']}@{tc(ini + p['inicio'] - f2s(f0))}" for p in ws)
        else:
            txt = " ".join(p["texto"] for p in ws)
        linhas.append(f"[{s['id']}] {tc(ini)}–{tc(fim)} {txt} | corte {fim:.3f}s")
    off += f1 - f0
linhas.append(f"# duração total {tc(f2s(off))} ({off} frames)")
od = os.path.join(a.pasta, "_CLAUDE", "mapa")
os.makedirs(od, exist_ok=True)
if not a.palavras and a.de is None:
    open(os.path.join(od, "fala_sequencia.txt"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
print("\n".join(linhas))
