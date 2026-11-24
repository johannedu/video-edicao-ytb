"""Marca os pontos marcantes da legenda (estilos do legenda.json do perfil, ex.: minimalista).

Uso: python legendas_destaques.py <pasta do vídeo> [--sem-hook] [--sem-oferta]
Roda depois do legendas_blocos.py (e das correções de grafia), antes do legendas_hf_build.py. Mexe só no
_CLAUDE/legendas/legendas.json:
- "quarenta por cento" (três blocos) vira um bloco "40%";
- hook: todos os blocos da 1ª frase (até o primeiro . ? ! :) recebem "estilo": "hook";
- oferta: o bloco "40%" + o "off" ou o "de desconto" seguinte viram um bloco só, "40% off", com "estilo": "oferta".
Pode rodar de novo: o que já está marcado fica como está. Ids renumerados (l01…).
Criado em 23/11 no lote minimalista 4620-4628.
"""
import sys, os, re, json, argparse

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--sem-hook", action="store_true")
ap.add_argument("--sem-oferta", action="store_true")
a = ap.parse_args()
f = os.path.join(a.pasta, "_CLAUDE", "legendas", "legendas.json")
d = json.load(open(f, encoding="utf-8"))
B = d["blocos"]


def txt(b):
    return b["palavras"][0]["t"]


def juntar(i, j, novo):
    """blocos i..j (inclusive) viram um só, com o texto novo."""
    a_, c = B[i], B[j]
    a_["palavras"] = [{"t": novo, "ini": a_["palavras"][0]["ini"], "fim": c["palavras"][-1]["fim"]}]
    a_["fim"] = c["fim"]
    return a_


log, out, i = [], [], 0
while i < len(B):  # "quarenta por cento" → "40%"
    ts = [txt(x).lower().strip(",.") for x in B[i:i + 3]]
    if ts == ["quarenta", "por", "cento"]:
        pont = txt(B[i + 2])[len("cento"):]
        out.append(juntar(i, i + 2, "40%" + pont)); log.append("quarenta por cento → 40%"); i += 3; continue
    out.append(B[i]); i += 1
B = out

if not a.sem_oferta:
    out, i = [], 0
    while i < len(B):
        b = B[i]
        if txt(b).startswith("40%") and b.get("estilo") != "oferta":
            nx = [txt(x).lower().strip(".,") for x in B[i + 1:i + 3]]
            j = i + 1 if nx[:1] == ["off"] else (i + 2 if nx[:2] == ["de", "desconto"] else i)
            nb = juntar(i, j, "40% off"); nb["estilo"] = "oferta"
            out.append(nb); log.append(f"oferta {nb['inicio']:.1f}–{nb['fim']:.1f}"); i = j + 1; continue
        out.append(b); i += 1
    B = out

if not a.sem_hook:
    # 24/11: a transcrição nem sempre traz ponto (lote isca-playbook): a frase também acaba quando o bloco seguinte
    # começa com maiúscula (nome próprio e sigla não contam) e o hook nunca passa do fim do gancho do mapa
    PROPRIOS = {"laquila", "whatsapp", "meta", "google", "instagram", "facebook", "youtube"}
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import estado
        gancho_fim = float(estado.ler(a.pasta).get("motions", {}).get("plano", {}).get("gancho_fim") or 1e9)
    except Exception:
        gancho_fim = 1e9
    def abre_frase(b):
        w = re.sub(r"[^\wà-úÀ-Ú%]", "", txt(b).split(" ")[0]) if txt(b) else ""
        return bool(w) and w[0].isupper() and not (w.isupper() and len(w) > 1) and w.lower() not in PROPRIOS
    for k, b in enumerate(B):
        if b.get("estilo") == "oferta" or b["inicio"] >= gancho_fim - 0.01 or (k > 0 and abre_frase(b)):
            break
        b["estilo"] = "hook"
        if txt(b).endswith((".", "?", "!", ":")):
            break

for k, b in enumerate(B, 1):
    b["id"] = f"l{k:02d}"
d["blocos"] = B
json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("hook:", " ".join(txt(b) for b in B if b.get("estilo") == "hook") or "—")
print(", ".join(log) or "sem oferta")
