"""Transcreve a narração no ElevenLabs Scribe (tempo por palavra) e grava public/palavras.json.
Chave só pela variável ELEVENLABS_API_KEY. Não reenvia se work/scribe_raw.json já existir."""
import json, os, sys, requests

sys.stdout.reconfigure(encoding="utf-8")
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = os.path.join(base, "work", "scribe_raw.json")
if not os.path.exists(raw):
    chave = os.environ.get("ELEVENLABS_API_KEY")
    if not chave:
        sys.exit("ERRO: ELEVENLABS_API_KEY ausente")
    dados = [("model_id", "scribe_v2"), ("language_code", "por"), ("timestamps_granularity", "word"),
             ("keyterms", "Laquila"), ("keyterms", "Grupo Laquila")]
    with open(os.path.join(base, "public", "narracao.wav"), "rb") as f:
        r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": chave},
                          data=dados, files={"file": ("narracao.wav", f, "audio/wav")}, timeout=600)
    if r.status_code != 200:
        sys.exit(f"ERRO {r.status_code}: {r.text[:300]}")
    json.dump(r.json(), open(raw, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
d = json.load(open(raw, encoding="utf-8"))
pal = [{"w": w["text"], "s": round(w["start"], 3), "e": round(w["end"], 3)} for w in d["words"] if w.get("type") == "word"]
json.dump(pal, open(os.path.join(base, "public", "palavras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(" ".join(f"{i}:{p['w']}@{p['s']}" for i, p in enumerate(pal)))
