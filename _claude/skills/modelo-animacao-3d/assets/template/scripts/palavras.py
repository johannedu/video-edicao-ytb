"""Converte a transcrição do ElevenLabs Scribe (scribe_raw.json) no public/palavras.json do projeto: [{w, s, e}].

Uso: python scripts/palavras.py <scribe_raw.json> [public/palavras.json] [--desloca 0.0]
--desloca soma segundos a todos os tempos (use se a narração foi aparada no começo).
"""
import json, sys
args = [a for a in sys.argv[1:] if not a.startswith("--")]
desl = 0.0
if "--desloca" in sys.argv:
    desl = float(sys.argv[sys.argv.index("--desloca") + 1]); args = [a for a in args if a != str(desl) and a != sys.argv[sys.argv.index("--desloca") + 1]]
raw, saida = args[0], (args[1] if len(args) > 1 else "public/palavras.json")
d = json.load(open(raw, encoding="utf-8"))
out = [{"w": w["text"].strip(), "s": round(w["start"] + desl, 3), "e": round(w["end"] + desl, 3)}
       for w in d["words"] if w.get("type") == "word" and w["text"].strip()]
json.dump(out, open(saida, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(out), "palavras ->", saida)
