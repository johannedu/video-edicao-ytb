"""Gera os blocos de legenda (palavra por palavra) no tempo da sequência, respeitando o motion.

Uso: python legendas_blocos.py <pasta do vídeo> [--max_palavras N (padrão: o do perfil)] [--max_chars 22] [--termos "Laquila;Meta"]
Lê:  estado (cortes, motions.itens com 'legenda': normal | faixa_apresentador | some), palavras.json, briefing (termos)
Grava: _CLAUDE/legendas/legendas.json  {blocos:[{id,inicio,fim,modo,palavras:[{t,ini,fim}],chave:null}]}
       e imprime os blocos numerados para o Claude escolher as palavras-chave (campo "chave": índice da palavra).
Regras: quebra em pontuação, em frase nova sem ponto (maiúscula no meio, 23/11), em pausa ≥ 0,25 s, em corte de segmento com pausa, ao passar max_palavras/max_chars;
nunca termina bloco em artigo/preposição/conjunção curta; bloco dentro de item 'some' é descartado (a tela já
mostra o texto); o bloco segura até o próximo começar (máx. +0,6 s depois da última palavra).
Se já existir legendas.json com chaves escolhidas, preserva as chaves dos blocos de mesmo texto.
"""
import sys, os, json, re, argparse
sys.path.insert(0, os.path.dirname(__file__))
from tempo import s2f, f2s, tc
import estado

FRACAS = {"a", "o", "as", "os", "um", "uma", "de", "do", "da", "dos", "das", "e", "que", "em", "no", "na", "nos", "nas",
          "pra", "para", "por", "com", "se", "seu", "sua", "nosso", "nossa", "ao", "à", "como", "tanto"}
ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--max_palavras", type=int, default=None, help="padrão: max_palavras do pecas/legenda.json do perfil, senão 4")
ap.add_argument("--max_chars", type=int, default=22)
a = ap.parse_args()
d = estado.ler(a.pasta)
if a.max_palavras is None:  # 24/11: palavras por tela vêm do perfil (legenda do minimalista = 1, regra de todos os estilos)
    _lj = os.path.join(os.path.dirname(__file__), "..", "perfis", d.get("perfil", "padrao"), "pecas", "legenda.json")
    a.max_palavras = (json.load(open(_lj, encoding="utf-8")).get("max_palavras") if os.path.exists(_lj) else None) or 4
pal = json.load(open(os.path.join(a.pasta, "_CLAUDE", "transcricao", "palavras.json"), encoding="utf-8"))

# palavras no tempo da sequência
seq, off = [], 0
for s in d["cortes"]["segmentos"]:
    f0, f1 = s2f(s["inicio"]), s2f(s["fim"])
    for p in pal:
        if not p.get("evento") and p["inicio"] >= f2s(f0) - 0.02 and p["fim"] <= f2s(f1) + 0.05:
            seq.append({"t": p["texto"], "ini": round(f2s(off) + max(0, p["inicio"] - f2s(f0)), 3),
                        "fim": round(f2s(off) + min(f2s(f1 - f0), p["fim"] - f2s(f0)), 3), "seg": s["id"]})
    off += f1 - f0
total = f2s(off)

# frase nova sem pontuação na transcrição (o Scribe às vezes não põe ponto): maiúscula no meio do texto abre bloco novo
# (lote isca-playbook 23/11: "travando Se a campanha" → "travando" | "Se a campanha"). Siglas, nomes próprios e
# sequências de título ("Saiba Mais") não quebram.
PROPRIOS = {"laquila", "whatsapp", "meta", "google", "instagram", "facebook", "youtube"}
def _limpa(t): return re.sub(r"[^\wà-úÀ-Ú]", "", t)
def novafrase(i):
    if i == 0 or i >= len(seq): return False
    t = _limpa(seq[i]["t"]); ta = _limpa(seq[i - 1]["t"])
    if not t or not t[0].isupper(): return False
    if t.isupper() and len(t) > 1: return False          # sigla (CPL, CTR)
    if t.lower() in PROPRIOS: return False
    if ta and ta[0].isupper() and not re.search(r"[.!?;:,]$", seq[i - 1]["t"]) and ta.lower() not in PROPRIOS and not (ta.isupper() and len(ta) > 1):
        return False                                       # sequência de título (Saiba Mais)
    return True
blocos, cur = [], []
def fecha():
    global cur
    if cur:
        blocos.append(cur)
    cur = []
for i, w in enumerate(seq):
    if cur:
        ant = cur[-1]
        chars = len(" ".join(x["t"] for x in cur + [w]))
        nf = novafrase(i)
        # fim de frase logo depois desta palavra: aceita 1 palavra a mais para não sobrar palavra solta (23/11)
        fim_frase_w = i + 1 >= len(seq) or novafrase(i + 1) or re.search(r"[.!?;:]$", w["t"]) or seq[i + 1]["ini"] - w["fim"] >= 0.25
        cabe_mais = a.max_palavras >= 3 and fim_frase_w and len(cur) < a.max_palavras + 1 and chars <= a.max_chars + 6
        quebra = (re.search(r"[.,!?;:]$", ant["t"]) or w["ini"] - ant["fim"] >= 0.25 or nf
                  or ((len(cur) >= a.max_palavras or chars > a.max_chars) and not cabe_mais))
        pausa = re.search(r"[.,!?;:]$", ant["t"]) or w["ini"] - ant["fim"] >= 0.25 or nf
        if quebra:
            # não deixa palavra(s) fraca(s) no fim do bloco: leva para o começo do próximo
            levar = []
            if not pausa:
                while len(cur) > 1 and re.sub(r"[^\wà-ú]", "", cur[-1]["t"].lower()) in FRACAS:
                    levar.insert(0, cur.pop())
            fecha()
            cur = levar
    cur.append(w)
fecha()

itens = d.get("motions", {}).get("itens", [])
def modo(t):
    for it in itens:
        if it["inicio"] - 0.001 <= t < it["fim"]:
            return it.get("legenda", "normal")
    return "normal"

velho = {}
lp = os.path.join(a.pasta, "_CLAUDE", "legendas", "legendas.json")
if os.path.exists(lp):
    for b in json.load(open(lp, encoding="utf-8"))["blocos"]:
        velho[" ".join(w["t"] for w in b["palavras"])] = b.get("chave")

saida = []
for k, b in enumerate(blocos):
    m = modo(b[0]["ini"])
    if m == "some":
        continue
    if any(it.get("legenda") == "some" and it["inicio"] - 0.001 <= b[0]["ini"] + 0.15 < it["fim"] for it in itens):
        continue  # começaria colado numa tela cheia
    prox = blocos[k + 1][0]["ini"] if k + 1 < len(blocos) else total
    fim = min(prox, b[-1]["fim"] + 0.6)
    # não atravessa a entrada de um item 'some'
    for it in itens:
        if it.get("legenda") == "some" and b[0]["ini"] < it["inicio"] < fim:
            fim = it["inicio"]
    texto = " ".join(w["t"] for w in b)
    saida.append({"id": f"l{len(saida) + 1:02d}", "inicio": b[0]["ini"], "fim": round(fim, 3), "modo": m,
                  "palavras": [{"t": w["t"], "ini": w["ini"], "fim": w["fim"]} for w in b], "chave": velho.get(texto)})
os.makedirs(os.path.dirname(lp), exist_ok=True)
json.dump({"blocos": saida}, open(lp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(saida)} blocos (descartados sob telas cheias: {len(blocos) - len(saida)})")
for b in saida:
    ws = " ".join(f"{i}:{w['t']}" for i, w in enumerate(b["palavras"]))
    print(f"  {b['id']} {tc(b['inicio'])}–{tc(b['fim'])} [{b['modo'][:5]}] {ws}" + (f"  ← chave {b['chave']}" if b["chave"] is not None else ""))
