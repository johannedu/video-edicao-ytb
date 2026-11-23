"""Do rascunho de sons para a trilha de efeitos pronta (WAV), com alinhamento e nível calculados.

Uso: python som_gravar.py <pasta do vídeo>
Lê:  _CLAUDE/som/rascunho.json  [{"id":"sfx01","tempo":5.83,"arquivo":"impact/impact_20_deep-impact.wav",
        "alinhar":"pico"|"inicio","camada":"principal"|"grave"|"apoio"|"doce","ganho":0,"antecipa":1,"max":1.5,"evento":"..."}]
     _ferramentas/sfx_catalogo.json (início útil e tempo até o pico), estado (duração do vídeo)
Regras:
- "pico": o pico do som cai no tempo do evento (whoosh, impacto com crescendo); "inicio": o som começa no evento
  (pop, clique, ding). "antecipa" adianta N quadros (padrão 1 para "inicio", 0 para "pico") — perfil: batida 1–2 frames antes.
- Nível: pico normalizado para o alvo da categoria (dBFS) + "ganho". Camada grave −3 dB, apoio −4 dB, doce −8 dB.
- Fade de 1 quadro na entrada e na saída; "max" corta a cauda (s).
Avisos: arquivo não achado, mesmo arquivo repetido em < 20 s, dois principais a < 0,15 s.
Grava: _CLAUDE/som/sfx_vNN.wav (48 kHz estéreo) e o bloco sfx no estado (itens com início exato, ganho, versão).
"""
import sys, os, re, json, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from tempo import tc, FPS
import estado

ALVO = {"whoosh": -19, "impact": -15, "pop": -19, "click": -21, "extras": -20, "riser": -21}
CAMADA = {"principal": 0, "grave": -3, "apoio": -4, "doce": -8}
SR = 48000
pasta = sys.argv[1]
d = estado.ler(pasta)
sd = os.path.join(pasta, "_CLAUDE", "som")
rasc = json.load(open(os.path.join(sd, "rascunho.json"), encoding="utf-8"))
cat_p = os.path.join(os.path.dirname(__file__), "..", "sfx_catalogo.json")
cat = json.load(open(cat_p, encoding="utf-8"))
bib = cat["biblioteca"]
cat = {s["arquivo"]: s for s in cat["sons"]}
mot = d["motions"]
# duração = sequência inteira (cortes + segurar_fim), a mesma conta do montar.py e do legendas_hf_build.py.
# Antes era o fim do último motion, o que cortava os efeitos depois dele (minimalista: motion acaba antes do vídeo).
from tempo import s2f
_nf = sum(s2f(s["fim"]) - s2f(s["inicio"]) for s in d["cortes"]["segmentos"])
total = (_nf + s2f(float(mot["plano"].get("segurar_fim", 0) or 0))) / FPS
buf = np.zeros((int(total * SR) + SR, 2), dtype=np.float32)
avisos, itens, usados = [], [], {}
for r in sorted(rasc, key=lambda x: x["tempo"]):
    c = cat.get(r["arquivo"])
    if not c:
        avisos.append(f"{r['id']}: arquivo não está no catálogo: {r['arquivo']}"); continue
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(bib, r["arquivo"]), "-ac", "2", "-ar", str(SR),
                                      "-f", "f32le", "-"], capture_output=True).stdout, dtype=np.float32).reshape(-1, 2).copy()
    x = x[int(c["inicio_util"] * SR):]
    if r.get("max"):
        x = x[: int(r["max"] * SR)]
    f1 = int(SR / FPS)
    x[:f1] *= np.linspace(0, 1, f1)[:, None]
    x[-f1:] *= np.linspace(1, 0, f1)[:, None]
    pico = float(np.abs(x).max()) + 1e-9
    ganho_db = ALVO.get(c["categoria"], -20) + CAMADA.get(r.get("camada", "principal"), 0) + r.get("ganho", 0) - 20 * np.log10(pico)
    x *= 10 ** (ganho_db / 20)
    alinhar = r.get("alinhar", "inicio")
    antecipa = r.get("antecipa", 1 if alinhar == "inicio" else 0)
    ini = r["tempo"] - (c["pico"] if alinhar == "pico" else 0) - antecipa / FPS
    if ini < 0:
        x = x[int(-ini * SR):]; ini = 0
    i0 = int(round(ini * SR))
    n = min(len(x), len(buf) - i0)
    buf[i0:i0 + n] += x[:n]
    ult = usados.get(r["arquivo"])
    if ult is not None and r["tempo"] - ult < 20:
        avisos.append(f"{r['id']}: {r['arquivo']} repetido a {r['tempo'] - ult:.1f}s do anterior")
    usados[r["arquivo"]] = r["tempo"]
    itens.append({**r, "inicio": round(ini, 4), "ganho_db": round(float(ganho_db), 1), "dur": round(n / SR, 3)})
pr = [i for i in itens if i.get("camada", "principal") == "principal"]
for a_, b_ in zip(pr, pr[1:]):
    if b_["tempo"] - a_["tempo"] < 0.15:
        avisos.append(f"{a_['id']} e {b_['id']}: dois principais colados ({b_['tempo'] - a_['tempo']:.2f}s)")
pk = float(np.abs(buf).max())
if pk > 0.95:
    buf *= 0.95 / pk
    avisos.append(f"pico da trilha {20*np.log10(pk):.1f} dBFS: reduzida para não clipar")
vs = [int(m.group(1)) for f in os.listdir(sd) if (m := re.match(r"sfx_v(\d+)\.wav$", f))]
v = max(vs + [0]) + 1
saida = os.path.join(sd, f"sfx_v{v:02d}.wav")
pcm = (np.clip(buf[: int(total * SR)], -1, 1) * 32767).astype(np.int16)
import wave
with wave.open(saida, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
d = estado.ler(pasta)
d.setdefault("sfx", {})["itens"] = itens
d["sfx"]["render"] = {"arquivo": os.path.relpath(saida, pasta).replace("\\", "/"), "versao": v}
estado.gravar(pasta, d)
print(f"{len(itens)} sons · trilha {saida} · {len(itens)/total:.2f} sons/s")
print("Avisos: " + ("\n  " + "\n  ".join(avisos) if avisos else "nenhum"))
