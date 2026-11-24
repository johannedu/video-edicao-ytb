"""Gera a narração na ElevenLabs e os tempos por palavra (sem Scribe).

Uso: python scripts/voz_eleven.py work/narracao.txt [--voz 36rVQA1AOIPwpA3Hg1tC] [--modelo eleven_multilingual_v2]
Grava: work/voz.mp3, work/align.json, public/narracao.wav (48 kHz) e public/palavras.json ([{w, s, e}]).
Chave só pela variável ELEVENLABS_API_KEY (permissões: Text to Speech + Voices).
Voz padrão: Matheus - Friendly and Energetic (biblioteca da ElevenLabs), escolhida por Johann em 24/11.
Números por extenso no texto ("vinte e seis") para a leitura sair certa.
"""
import os, sys, json, base64, argparse, subprocess, requests
ap = argparse.ArgumentParser(); ap.add_argument("texto"); ap.add_argument("--voz", default="36rVQA1AOIPwpA3Hg1tC"); ap.add_argument("--modelo", default="eleven_multilingual_v2")
a = ap.parse_args()
txt = open(a.texto, encoding="utf-8").read().strip()
r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{a.voz}/with-timestamps?output_format=mp3_44100_128",
                  headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}, json={"text": txt, "model_id": a.modelo, "language_code": "pt"})
if not r.ok: raise SystemExit(f"ERRO {r.status_code}: {r.text[:300]}")
d = r.json(); os.makedirs("work", exist_ok=True)
open("work/voz.mp3", "wb").write(base64.b64decode(d["audio_base64"])); json.dump(d["alignment"], open("work/align.json", "w"))
al = d["alignment"]; out, cur, cs, ce = [], "", 0, 0
for c, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
    if c.isspace():
        if cur: out.append({"w": cur.replace('"', ''), "s": round(cs, 3), "e": round(ce, 3)}); cur = ""
        continue
    if not cur: cs = s
    cur += c; ce = e
if cur: out.append({"w": cur.replace('"', ''), "s": round(cs, 3), "e": round(ce, 3)})
json.dump(out, open("public/palavras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "work/voz.mp3", "-ar", "48000", "-ac", "2", "public/narracao.wav"], check=True)
print(f"ok: {len(out)} palavras, {out[-1]['e']:.1f} s")
