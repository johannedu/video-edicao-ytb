"""Rascunho de efeitos para o motion "texto em volta" (CTAs do lote 4x4).

Uso: python som_texto_volta.py <pasta do vídeo> [variacao]
Lê:  _CLAUDE/motion/hf_atras/index.html e hf_frente/index.html (tempos de cada palavra e do botão, como renderizados).
Grava: _CLAUDE/som/rascunho.json  → depois som_gravar.py.
Desenho (Johann 24/11, v2: "sfx muito infantil — clique de teclado, whoosh leve, não precisa ser em toda palavra"):
- palavra pequena (arco ou frente): tecla de teclado (click_47…55_tecla, cortadas da gravação Key Presses 01),
  só se o último som foi há ≥ ESPACO s (não em toda palavra);
- 1ª palavra grande (atrás ou na frente): whoosh leve com pico na chegada; sem baque, sem pop;
- botão: whoosh leve de subida + um clique de confirmação; o pulso não tem som.
variacao gira o começo das listas para os vídeos do lote não soarem iguais.
"""
import sys, os, re, json

pasta = sys.argv[1]
var = int(sys.argv[2]) if len(sys.argv) > 2 else 0
ESPACO = 0.30
m = os.path.join(pasta, "_CLAUDE", "motion")
ES = "Epidemic Sound"
TECLA = [f"click/click_{i}_tecla-{i - 46:02d}.wav" for i in range(47, 56)]
WHOOSH = [f"whoosh/ES_Designed, Whoosh, Soft Airy - {ES}.wav", f"whoosh/ES_Swooshes, Whoosh, Designed, Swoosh, Light - {ES}.wav",
          f"whoosh/ES_User Interface, Motion, Swipe 08 - {ES}.wav", f"whoosh/ES_Swooshes, Swish, Short, Tonal Flyby - {ES}.wav"]

cont = {}


def pega(lista, chave):
    i = cont.get(chave, var)
    cont[chave] = i + 1
    return lista[i % len(lista)]


palavras = []  # (tempo, papel, id)
for cam in ("atras", "frente"):
    h = open(os.path.join(m, f"hf_{cam}", "index.html"), encoding="utf-8").read()
    classe = {i: c for i, c in re.findall(r'<div id="([^"]+)" class="w ?([^"]*)"', h)}
    for sel, t in re.findall(r'tl\.fromTo\("#([^"]+)", \{opacity:0, y:-70.*?\}, ([\d.]+)\);', h):
        c = classe.get(sel, "").strip()
        papel = {"t-grande": "grande", "t-frente": "frente", "t-frente_grande": "grande"}.get(c, "arco")
        if papel == "grande" and not sel.endswith("-w0"):
            papel = "frente"  # 2ª palavra do bloco grande: trata como pequena
        palavras.append((float(t), papel, sel))
    b = re.search(r'tl\.fromTo\("#botao".*?, ([\d.]+)\);', h)
    if b:
        palavras.append((float(b.group(1)), "botao", "botao"))

r = []


def som(t, arq, al, camada, ganho, ev, max_):
    r.append({"tempo": round(t, 4), "arquivo": arq, "alinhar": al, "camada": camada, "ganho": ganho, "evento": ev, "max": max_})


# primeiro os fortes (grande, botão), depois as teclas onde sobra espaço
for t, papel, sel in sorted(palavras):
    if papel == "grande":
        som(t + 0.03, pega(WHOOSH, "wh"), "pico", "principal", -6, f"{sel} palavra grande chega", 0.9)
    elif papel == "botao":
        junto = any(p == "grande" and abs(tt - t) < 0.3 for tt, p, _ in palavras)
        som(t + 0.12, pega(WHOOSH, "wh"), "pico", "apoio" if junto else "principal", -7, "botão sobe", 0.9)
        som(t + 0.25, f"click/ES_User Interface, Click, UI Buttons, Simple, Select - {ES}.wav", "inicio", "apoio", -2, "botão assenta", 0.3)
for t, papel, sel in sorted(palavras):
    if papel in ("arco", "frente") and all(abs(x["tempo"] - t) >= ESPACO for x in r):
        som(t, pega(TECLA, "tecla"), "inicio", "apoio", 0, f"{sel} cai", 0.2)

r = [{"id": f"sfx{i + 1:02d}", **x} for i, x in enumerate(sorted(r, key=lambda x: x["tempo"]))]
os.makedirs(os.path.join(pasta, "_CLAUDE", "som"), exist_ok=True)
json.dump(r, open(os.path.join(pasta, "_CLAUDE", "som", "rascunho.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
n_t = sum(1 for x in r if "tecla" in x["arquivo"])
print(f"{len(r)} sons · teclas {n_t} · whooshes {sum(1 for x in r if x['arquivo'].startswith('whoosh'))} · palavras {len(palavras)}")
