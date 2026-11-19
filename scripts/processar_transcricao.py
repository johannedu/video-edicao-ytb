"""Transforma a resposta do Scribe nos arquivos que o fluxo lê (grátis; pode rodar de novo à vontade).

Uso: python processar_transcricao.py <pasta do vídeo> [--pausa 0.3] [--quebra 0.5] [--margem_db 8]
Lê:  _CLAUDE/transcricao/scribe_raw.json e _CLAUDE/midia/*_16k.wav
Grava em _CLAUDE/transcricao/:
  palavras.json  cada palavra: id, texto, inicio, fim, falante, db (nível RMS da palavra), voz (P/B/?), evento
  frases.json    frases com palavras, tempos, falante, db mediano e voz
  pausas.json    silêncios entre palavras ≥ --pausa s, com nível de áudio no trecho (para achar o que foi engolido)
  frases.txt     uma frase por linha: [voz] M:SS,d–M:SS,d texto  (+ [pausa X,Xs] entre frases)
Voz: P = principal (voz mais alta, microfone), B = bastidor (≥ margem_db mais baixa que a principal), ? = dúvida.
A principal é o falante com o nível mediano mais alto; uma frase de outro falante com nível perto do da
principal fica "?" (pode ser erro da separação de falantes).
"""
import sys, os, glob, json, argparse, re, wave
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from tempo import tc

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--pausa", type=float, default=0.3)
ap.add_argument("--quebra", type=float, default=0.5, help="pausa que quebra frase")
ap.add_argument("--margem_db", type=float, default=8.0)
a = ap.parse_args()
td = os.path.join(a.pasta, "_CLAUDE", "transcricao")
raw = json.load(open(os.path.join(td, "scribe_raw.json"), encoding="utf-8"))
wavp = glob.glob(os.path.join(a.pasta, "_CLAUDE", "midia", "*_16k.wav"))[0]
with wave.open(wavp) as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def db(t0, t1):
    s = x[max(0, int(t0 * sr)):max(int(t0 * sr) + 1, int(t1 * sr))]
    return float(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9)) if len(s) else -120.0


# palavras e eventos
pal = []
for w in raw["words"]:
    if w["type"] not in ("word", "audio_event") or w.get("start") is None:
        continue
    pal.append({"id": f"w{len(pal) + 1:04d}", "texto": w["text"].strip(), "inicio": round(w["start"], 3),
                "fim": round(w["end"], 3), "falante": w.get("speaker_id"), "evento": w["type"] == "audio_event",
                "logprob": w.get("logprob"), "db": round(db(w["start"], w["end"]), 1)})

# frases: quebra por pausa, pontuação final ou troca de falante
frases, atual = [], []
for i, p in enumerate(pal):
    if atual:
        ant = atual[-1]
        if (p["inicio"] - ant["fim"] >= a.quebra or p["falante"] != ant["falante"]
                or re.search(r"[.!?…]$", ant["texto"])):
            frases.append(atual)
            atual = []
    atual.append(p)
if atual:
    frases.append(atual)

# nível por falante e voz principal
nivel = {}
for f in frases:
    for p in f:
        if not p["evento"]:
            nivel.setdefault(p["falante"], []).append(p["db"])
med = {k: float(np.median(v)) for k, v in nivel.items()}
principal = max(med, key=med.get)
ref = med[principal]

saida_f = []
for n, f in enumerate(frases, 1):
    d = float(np.median([p["db"] for p in f if not p["evento"]] or [-120]))
    fal = f[0]["falante"]
    if fal == principal:
        voz = "P" if d > ref - a.margem_db else "?"
    else:
        voz = "B" if d <= ref - a.margem_db else "?"
    for p in f:
        p["voz"] = voz
    saida_f.append({"id": f"f{n:03d}", "inicio": f[0]["inicio"], "fim": f[-1]["fim"], "falante": fal, "db": round(d, 1),
                    "voz": voz, "texto": " ".join(p["texto"] for p in f), "palavras": [p["id"] for p in f]})

# pausas entre palavras, com nível do trecho (energia alta sem palavra = possível fala engolida)
piso = float(np.percentile([p["db"] for p in pal if not p["evento"]], 5))
pausas = []
for p0, p1 in zip(pal, pal[1:]):
    g = p1["inicio"] - p0["fim"]
    if g >= a.pausa:
        lv = db(p0["fim"], p1["inicio"])
        pausas.append({"inicio": p0["fim"], "fim": p1["inicio"], "dur": round(g, 2), "db": round(lv, 1),
                       "suspeita": bool(g >= 0.6 and lv > piso)})
inicio_audio = pal[0]["inicio"] if pal else 0
dur = len(x) / sr

json.dump(pal, open(os.path.join(td, "palavras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(saida_f, open(os.path.join(td, "frases.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(pausas, open(os.path.join(td, "pausas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

linhas = [f"# {os.path.basename(a.pasta)} · voz principal {principal} ({ref:.1f} dB) · "
          + " · ".join(f"{k} {v:.1f} dB" for k, v in med.items() if k != principal)
          + f" · [P] principal [B] bastidor [?] dúvida · {len(pal)} palavras · áudio {tc(dur)}"]
for i, f in enumerate(saida_f):
    if i:
        g = f["inicio"] - saida_f[i - 1]["fim"]
        if g >= a.pausa:
            linhas.append(f"    [pausa {g:.1f}s]".replace(".", ","))
    linhas.append(f"{f['id']} [{f['voz']}] {tc(f['inicio'])}–{tc(f['fim'])} {f['texto']}")
open(os.path.join(td, "frases.txt"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")

susp = [p for p in pausas if p["suspeita"]]
print(f"{len(pal)} palavras · {len(saida_f)} frases · principal {principal} ({ref:.1f} dB) · "
      f"outros: {', '.join(f'{k} {v:.1f} dB' for k, v in med.items() if k != principal) or 'nenhum'}")
print(f"vozes: P {sum(f['voz']=='P' for f in saida_f)} · B {sum(f['voz']=='B' for f in saida_f)} · ? {sum(f['voz']=='?' for f in saida_f)}")
print(f"pausas ≥{a.pausa}s: {len(pausas)} · longas (≥1s): {sum(p['dur']>=1 for p in pausas)} · suspeitas (som sem palavra): {len(susp)}")
for p in susp:
    print(f"  suspeita {tc(p['inicio'])}–{tc(p['fim'])} ({p['dur']}s, {p['db']} dB)")
