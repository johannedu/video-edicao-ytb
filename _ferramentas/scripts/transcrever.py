"""Transcreve o áudio do vídeo no ElevenLabs Scribe e guarda a resposta bruta (paga: nunca reenviar à toa).

Uso: python transcrever.py <pasta do vídeo> [--modelo scribe_v2] [--termos "a;b;c"] [--forcar]
- Lê o áudio em _CLAUDE/midia/*_16k.wav (gerado pelo normalizar.py).
- Chave só pela variável de ambiente ELEVENLABS_API_KEY (nunca em arquivo, comando ou log).
- Português (por), tempo por palavra, separação de falantes, eventos de áudio, termos do briefing (keyterms).
- Grava _CLAUDE/transcricao/scribe_raw.json. Se já existir, não chama a API (use --forcar só com motivo).
Depois rode processar_transcricao.py (grátis, pode rodar quantas vezes quiser).
"""
import sys, os, glob, json, argparse, time
import requests

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--modelo", default="scribe_v2")
ap.add_argument("--termos", default="")
ap.add_argument("--forcar", action="store_true")
a = ap.parse_args()

td = os.path.join(a.pasta, "_CLAUDE", "transcricao")
os.makedirs(td, exist_ok=True)
raw = os.path.join(td, "scribe_raw.json")
if os.path.exists(raw) and not a.forcar:
    raise SystemExit(f"Já transcrito: {raw} (nada foi enviado). Use --forcar só se precisar mesmo.")

chave = os.environ.get("ELEVENLABS_API_KEY")
if not chave:
    raise SystemExit("ERRO: variável ELEVENLABS_API_KEY não encontrada.")
wavs = glob.glob(os.path.join(a.pasta, "_CLAUDE", "midia", "*_16k.wav"))
if len(wavs) != 1:
    raise SystemExit(f"ERRO: esperava 1 áudio *_16k.wav em _CLAUDE/midia, achei {len(wavs)}")

dados = [("model_id", a.modelo), ("language_code", "por"), ("diarize", "true"),
         ("tag_audio_events", "true"), ("timestamps_granularity", "word")]
for t in [t.strip() for t in a.termos.split(";") if t.strip()]:
    dados.append(("keyterms", t[:50]))

t0 = time.time()
with open(wavs[0], "rb") as f:
    r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": chave},
                      data=dados, files={"file": (os.path.basename(wavs[0]), f, "audio/wav")}, timeout=600)
if r.status_code != 200:
    raise SystemExit(f"ERRO {r.status_code}: {r.text[:500]}")
j = r.json()
j["_pedido"] = {"modelo": a.modelo, "parametros": [d for d in dados], "audio": os.path.basename(wavs[0]),
                "segundos_resposta": round(time.time() - t0, 1)}
with open(raw, "w", encoding="utf-8") as f:
    json.dump(j, f, ensure_ascii=False, indent=1)
dur = j.get("audio_duration_secs")
print(f"ok: {raw} · idioma {j.get('language_code')} ({j.get('language_probability')}) · {dur}s de áudio · "
      f"{sum(1 for w in j.get('words', []) if w.get('type') == 'word')} palavras")
