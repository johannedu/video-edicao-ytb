"""Gera/atualiza o catálogo da biblioteca de efeitos (não mexe nos arquivos de Johann).

Uso: python sfx_catalogo.py [--biblioteca C:/…/sfx] [--forcar]
Para cada áudio (por pasta = categoria): duração total, início útil (fim do silêncio inicial, −50 dBFS),
duração útil, tempo até o pico (a partir do início útil, janela de 10 ms), ataque (tempo de 10% a 90% do pico:
seco < 30 ms, crescendo > 200 ms), brilho (centroide espectral em Hz), pico e RMS em dBFS.
Grava _ferramentas/sfx_catalogo.json. Mantém campos manuais (favorito, a_conferir, nota) de quem já estava lá.
"""
import os, sys, json, subprocess, argparse
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--biblioteca", default=os.path.join(AQUI, "..", "..", "sfx"))
ap.add_argument("--forcar", action="store_true")
a = ap.parse_args()
SR = 22050
cat_p = os.path.join(AQUI, "..", "sfx_catalogo.json")
velho = {x["arquivo"]: x for x in json.load(open(cat_p, encoding="utf-8"))["sons"]} if os.path.exists(cat_p) else {}

def ler(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32)

sons = []
bib = os.path.abspath(a.biblioteca)
for raiz, _, arqs in os.walk(bib):
    for nome in sorted(arqs):
        if not nome.lower().endswith((".wav", ".mp3", ".aif", ".aiff", ".flac", ".ogg")):
            continue
        f = os.path.join(raiz, nome)
        rel = os.path.relpath(f, bib).replace("\\", "/")
        if rel in velho and not a.forcar:
            sons.append(velho[rel]); continue
        x = ler(f)
        if not len(x):
            continue
        hop = int(SR * 0.01)
        n = len(x) // hop
        env = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
        db = 20 * np.log10(env)
        acima = np.where(db > -50)[0]
        ini = acima[0] if len(acima) else 0
        fim = acima[-1] + 1 if len(acima) else n
        pk = int(np.argmax(env))
        pkv = env[pk]
        a10 = next((i for i in range(ini, pk + 1) if env[i] >= 0.1 * pkv), ini)
        a90 = next((i for i in range(ini, pk + 1) if env[i] >= 0.9 * pkv), pk)
        seg = x[ini * hop: fim * hop]
        spec = np.abs(np.fft.rfft(seg[: SR * 2] * np.hanning(min(len(seg), SR * 2)))) if len(seg) > 64 else np.zeros(2)
        freqs = np.fft.rfftfreq(min(len(seg), SR * 2), 1 / SR) if len(seg) > 64 else np.zeros(2)
        cent = float((spec * freqs).sum() / (spec.sum() + 1e-9))
        ataque = (a90 - a10) * 0.01
        item = {"arquivo": rel, "categoria": rel.split("/")[0], "dur": round(len(x) / SR, 3),
                "inicio_util": round(ini * 0.01, 3), "dur_util": round((fim - ini) * 0.01, 3),
                "pico": round((pk - ini) * 0.01, 3), "ataque": round(ataque, 3),
                "forma": "seco" if ataque < 0.03 else ("crescendo" if ataque > 0.2 else "medio"),
                "brilho_hz": int(cent), "pico_db": round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1),
                "rms_db": round(float(20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)), 1)}
        for k in ("favorito", "a_conferir", "nota"):
            if k in velho.get(rel, {}):
                item[k] = velho[rel][k]
        sons.append(item)
json.dump({"biblioteca": bib, "sons": sons}, open(cat_p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
from collections import Counter
print(f"{len(sons)} sons · " + ", ".join(f"{k} {v}" for k, v in Counter(s['categoria'] for s in sons).items()))
