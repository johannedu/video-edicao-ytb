"""Acha as notas de edição faladas ("nota de edição" … "fim da nota") na transcrição.

Uso: python notas.py <pasta do vídeo>
Lê _CLAUDE/transcricao/palavras.json; grava _CLAUDE/transcricao/notas.json e imprime o que achou.
Tolera variações da transcrição (nota de ediçã, notas de edição, fim de nota, fim das notas).
Abertura sem fechamento: termina na próxima pausa ≥ 1 s (confiança baixa).
"""
import sys, os, json, re, unicodedata


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.sub(r"[^a-z ]", "", "".join(c for c in t if unicodedata.category(c) != "Mn"))


pasta = sys.argv[1]
td = os.path.join(pasta, "_CLAUDE", "transcricao")
pal = [p for p in json.load(open(os.path.join(td, "palavras.json"), encoding="utf-8")) if not p.get("evento")]
txt = [norm(p["texto"]) for p in pal]
ABRE = re.compile(r"^notas? de edica?o?")
FECHA = re.compile(r"^fim d[aoe]s? notas?")
notas, i = [], 0
while i < len(pal):
    if ABRE.match(" ".join(txt[i:i + 3])):
        j, conf = i + 3, "alta"
        while j < len(pal) and not FECHA.match(" ".join(txt[j:j + 3])):
            j += 1
        if j < len(pal):
            fim = j + 2
        else:
            conf, fim = "baixa", i + 3
            while fim + 1 < len(pal) and pal[fim + 1]["inicio"] - pal[fim]["fim"] < 1.0:
                fim += 1
        fim = min(fim, len(pal) - 1)
        notas.append({"id": f"n{len(notas) + 1:02d}", "inicio": pal[i]["inicio"], "fim": pal[fim]["fim"],
                      "texto": " ".join(p["texto"] for p in pal[i + 3:j]), "confianca": conf,
                      "interpretacao": "", "etapa": ""})
        i = fim + 1
    else:
        i += 1
json.dump(notas, open(os.path.join(td, "notas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(notas)} notas" + "".join(f"\n  {n['id']} {n['inicio']:.1f}–{n['fim']:.1f}s ({n['confianca']}): {n['texto']}" for n in notas))
