"""Transforma a escolha do Claude (trechos por palavra) em segmentos com bordas ajustadas pela energia do áudio.

Uso: python cortes_bordas.py <pasta do vídeo> [--forcar]
Lê:  _CLAUDE/cortes/escolha.json   [{"de":"w0018","ate":"w0035","nota":"..."}, ...]  (ordem = ordem no vídeo)
     _CLAUDE/cortes/marcadores.json (opcional) [{"tipo":"sugestao","tempo":12.3,"texto":"..."}]
     _CLAUDE/transcricao/palavras.json e _CLAUDE/midia/*_16k.wav
Grava no estado: cortes {versao, segmentos[{id,inicio,fim,texto,de,ate}], parametros} e marcadores [{id,...}].
Regras (perfil estilo-cortes: ritmo apertado):
- dentro de um trecho, pausa entre palavras ≥ --pausa_max vira corte, deixando --ar de silêncio (metade de cada lado);
- borda inicial: começo da 1ª palavra − folga_ini, recuando mais (até 0,15 s) enquanto houver energia de fala
  (não comer a consoante inicial); borda final: fim da última palavra + folga_fim, avançando (até 0,2 s) enquanto
  houver energia (não comer o fim da sílaba);
- energia em pausa cortada (som sem palavra, ex.: "ééé" não transcrito) vira marcador "hesitacao" para conferir;
- tudo arredondado para frames (tempo.py). Não sobrescreve cortes aprovados (use --forcar para nova versão).
"""
import sys, os, glob, json, argparse, wave
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from tempo import s2f, f2s, tc
import estado

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--folga_ini", type=float, default=0.06)
ap.add_argument("--folga_fim", type=float, default=0.10)
ap.add_argument("--pausa_max", type=float, default=0.30)
ap.add_argument("--ar", type=float, default=0.14)
ap.add_argument("--forcar", action="store_true")
a = ap.parse_args()

d = estado.ler(a.pasta)
if d["etapas"].get("cortes") == "concluido" and not a.forcar:
    raise SystemExit("ERRO: cortes já aprovados; use --forcar para gerar nova versão.")
cd = os.path.join(a.pasta, "_CLAUDE", "cortes")
escolha = json.load(open(os.path.join(cd, "escolha.json"), encoding="utf-8"))
marc_in = json.load(open(os.path.join(cd, "marcadores.json"), encoding="utf-8")) if os.path.exists(os.path.join(cd, "marcadores.json")) else []
pal = json.load(open(os.path.join(a.pasta, "_CLAUDE", "transcricao", "palavras.json"), encoding="utf-8"))
idx = {p["id"]: i for i, p in enumerate(pal)}
wavp = glob.glob(os.path.join(a.pasta, "_CLAUDE", "midia", "*_16k.wav"))[0]
with wave.open(wavp) as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
dur = len(x) / sr
hop = int(sr * 0.01)
env = 20 * np.log10(np.sqrt((x[: len(x) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)  # 10 ms
voz_db = float(np.median([p["db"] for p in pal if p.get("voz") == "P" and not p.get("evento")] or [-25]))
limiar = voz_db - 18  # acima disso é fala da voz principal


def tem_fala(t):
    i = int(t / 0.01)
    return 0 <= i < len(env) and env[i] > limiar


def borda_ini(t):
    t0 = t - a.folga_ini
    lim = t - 0.15
    while t0 > lim and tem_fala(t0 - 0.01):
        t0 -= 0.01
    return max(0.0, t0)


def borda_fim(t):
    t1 = t + a.folga_fim
    lim = t + 0.20
    while t1 < lim and tem_fala(t1):
        t1 += 0.01
    return min(dur, t1)


segs, marcs = [], []
for e in escolha:
    ws = pal[idx[e["de"]]: idx[e["ate"]] + 1]
    ws = [p for p in ws if not p.get("evento")]
    # quebra nas pausas longas dentro do trecho
    grupos, g = [], [ws[0]]
    for p0, p1 in zip(ws, ws[1:]):
        gap = p1["inicio"] - p0["fim"]
        if gap >= a.pausa_max:
            grupos.append(g)
            g = []
            meio = env[int(p0["fim"] / 0.01) + 5: int(p1["inicio"] / 0.01) - 5]
            if len(meio) and np.percentile(meio, 90) > limiar:
                marcs.append({"tipo": "hesitacao", "tempo": round(p0["fim"], 2),
                              "texto": f"som sem palavra entre '{p0['texto']}' e '{p1['texto']}' (cortado): conferir"})
        g.append(p1)
    grupos.append(g)
    for k, g in enumerate(grupos):
        ini = borda_ini(g[0]["inicio"]) if k == 0 else g[0]["inicio"] - a.ar / 2
        fim = borda_fim(g[-1]["fim"]) if k == len(grupos) - 1 else g[-1]["fim"] + a.ar / 2
        segs.append({"inicio": f2s(s2f(ini)), "fim": f2s(s2f(fim)), "de": g[0]["id"], "ate": g[-1]["id"],
                     "texto": " ".join(p["texto"] for p in g)})

# junta segmentos que se encostam (sem corte real) e evita sobreposição
final = []
for s in segs:
    if final and s2f(s["inicio"]) <= s2f(final[-1]["fim"]) and idx[s["de"]] == idx[final[-1]["ate"]] + 1:
        final[-1]["fim"], final[-1]["ate"] = s["fim"], s["ate"]
        final[-1]["texto"] += " " + s["texto"]
    else:
        final.append(s)
for i, s in enumerate(final, 1):
    s["id"] = f"s{i:03d}"
    s["inicio"], s["fim"] = round(s["inicio"], 4), round(s["fim"], 4)

for m in marc_in:
    marcs.append(m)
marcs.sort(key=lambda m: m["tempo"])
for i, m in enumerate(marcs, 1):
    m["id"] = f"m{i:03d}"

versao = (d.get("cortes", {}).get("versao", 0) or 0) + 1
d["cortes"] = {"versao": versao, "segmentos": [{k: s[k] for k in ("id", "inicio", "fim", "texto", "de", "ate")} for s in final],
               "parametros": {"folga_ini": a.folga_ini, "folga_fim": a.folga_fim, "pausa_max": a.pausa_max, "ar": a.ar,
                              "limiar_db": round(limiar, 1)}}
d["marcadores"] = marcs
estado.gravar(a.pasta, d)
total = sum(s2f(s["fim"]) - s2f(s["inicio"]) for s in final)
print(f"cortes v{versao}: {len(final)} segmentos · {tc(dur)} → {tc(f2s(total))} · marcadores {len(marcs)}")
for s in final:
    print(f"  {s['id']} {tc(s['inicio'])}–{tc(s['fim'])} {s['texto'][:70]}")
for m in marcs:
    print(f"  {m['id']} {m['tipo']} {tc(m['tempo'])} {m['texto']}")
