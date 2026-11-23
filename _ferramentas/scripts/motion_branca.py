"""Gera a cena-fonte da TELA BRANCA (perfil minimalista) a partir do item do mapa e da transcrição.

Uso: python motion_branca.py <pasta do vídeo> [--id mo01] [--centro y] [--gap px] [--escala 1.4] [--largura 760] [--frames 3]
Card maior e mais rápido que o base.css a pedido de Johann (19/11, duas rodadas): largura 920, altura automática até 240 px na faixa 200–1440, palavra embaixo da pilha em 80 px, sobe em 3 quadros.
Área segura medida no check (0.9.70): o rodapé até top ≈1190 px; o título do 1º card abaixo de ≈250 px.
Lê:  estado (motions.itens[id]: inicio, fim, fases.cards[{palavra,tempo,titulo,descricao,icone}], cortes),
     _CLAUDE/transcricao/palavras.json, ícones Lucide em _CLAUDE/motion/hf/assets/icons/<icone>.svg
Opcional (organico): fases.destaques = [palavras] → classe .mn-ouro (dourada, maior).
Grava: _CLAUDE/motion/hf/src/<id>.html (blocos <style>/<markup>/<script> do motion_hf_build.py)
       e acrescenta/atualiza os eventos do item em _CLAUDE/motion/eventos.json.
Regras (estilo-motion do minimalista):
  - 2 quadros pretos no começo (.mn-preto), depois o branco já com a primeira palavra;
  - fase palavra: cada palavra falada no centro, troca seca no começo da fala dela, até a próxima;
  - fase lista: do 1º card em diante, a palavra falada vai para embaixo da pilha (.mn-rodape, posição fixa);
  - card entra na palavra que dá nome a ele (tempo exato da transcrição, a mais próxima do tempo do mapa),
    sobe 320 px em 3 quadros, expo.out, com blur 14 px → 0; a pilha cresce para baixo, ninguém mais se mexe;
  - pilha + rodapé centralizados como grupo em --centro (y da pilha completa); sai tudo de uma vez no corte
    (o flash de negativo é do montar.py, por camera.flashes).
"""
import sys, os, json, re, argparse, html
sys.path.insert(0, os.path.dirname(__file__))
from tempo import s2f, f2s
import estado

PROPRIOS = {"laquila": "Laquila", "google": "Google", "meta": "Meta", "ia": "IA", "instagram": "Instagram"}
CARD_H, GAP, ROD_GAP, ROD_H = 118, 44, 40, 48

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--id", default=None)
ap.add_argument("--centro", type=int, default=None, help="y do centro do grupo (padrão: meio da área segura)")
ap.add_argument("--gap", type=int, default=None, help="vão entre cards (padrão: 12%% da altura do card)")
ap.add_argument("--escala", type=float, default=None, help="tamanho do card x base.css (padrão: o maior até 1.7 que cabe na área segura)")
ap.add_argument("--area", default="200,1440", help="faixa vertical (topo,base) onde pilha + rodapé ficam centralizados")
ap.add_argument("--rodape_px", type=int, default=80, help="tamanho da palavra embaixo da pilha (base.css: 40; Johann pediu 2× em 19/11)")
ap.add_argument("--altura_max", type=int, default=240, help="altura máxima do card em px")
ap.add_argument("--largura", type=int, default=920, help="largura do card em px (base.css: 570)")
ap.add_argument("--frames", type=int, default=3, help="quadros da subida do card")
ap.add_argument("--subida", type=int, default=320, help="px que o card sobe")
a = ap.parse_args()
d = estado.ler(a.pasta)
it = next(i for i in d["motions"]["itens"] if (a.id is None and i.get("palco") == "branca") or i["id"] == a.id)
iid, ini, fim = it["id"], it["inicio"], it["fim"]
D = round(fim - ini, 3)
hf = os.path.join(a.pasta, "_CLAUDE", "motion", "hf")

# palavras no tempo da sequência (mesma conta do fala_sequencia.py)
pal = json.load(open(os.path.join(a.pasta, "_CLAUDE", "transcricao", "palavras.json"), encoding="utf-8"))
seq, off = [], 0
for s in d["cortes"]["segmentos"]:
    f0, f1 = s2f(s["inicio"]), s2f(s["fim"])
    base = f2s(off)
    for p in pal:
        if not p.get("evento") and p["inicio"] >= f2s(f0) - 0.02 and p["fim"] <= f2s(f1) + 0.05:
            seq.append((round(base + p["inicio"] - f2s(f0), 3), p["texto"]))
    off += f1 - f0
ws = [(t, w) for t, w in seq if ini - 0.01 <= t < fim]


def limpa(w):
    w = re.sub(r"[,?!;:…\"“”]|\.(?!\d)", "", w).strip()  # mantém o ponto de milhar (4.750)
    return PROPRIOS.get(w.lower(), w.lower())


def norm(w):
    return limpa(w).lower()


# cards no tempo exato da palavra
cards = []
for c in it["fases"]["cards"]:
    cand = [(abs(t - c["tempo"]), t) for t, w in ws if norm(w).startswith(norm(c["palavra"]))]
    if not cand:
        raise SystemExit(f"palavra do card não achada: {c['palavra']}")
    t = min(cand)[1]
    cards.append({**c, "t": round(t - ini, 3)})
t_lista = cards[0]["t"]

# layout: pilha completa + rodapé centralizados como grupo na área --area (padrão 200–1440: passa um pouco da área
# segura do check, que é 252–1238, para o card ficar mais alto — pedido de Johann, 19/11)
SEG_TOPO, SEG_BASE = (int(x) for x in a.area.split(","))
ROD_H = round(a.rodape_px * 1.2)
n = len(cards)
if a.escala:
    ch = round(CARD_H * a.escala)
else:
    ch = min(a.altura_max, round((SEG_BASE - SEG_TOPO - ROD_GAP - ROD_H) / (n + 0.12 * (n - 1))))
esc = min(ch / CARD_H, 1.7)  # respiros, cantos e letras acompanham a altura até 1,7×
gap = a.gap if a.gap is not None else round(0.12 * ch)
H = n * ch + (n - 1) * gap
G = H + ROD_GAP + ROD_H
centro = a.centro or (SEG_TOPO + SEG_BASE) / 2
topo = max(200, round(centro - G / 2))
rod_top = topo + H + ROD_GAP


def icone(nome):
    p = os.path.join(hf, "assets", "icons", f"{nome}.svg")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S).strip()
    s = re.sub(r'stroke="currentColor"', 'stroke="#C9A45C"', s)
    s = re.sub(r'stroke-width="2"', 'stroke-width="1.75"', s)
    s = re.sub(r'\s(width|height)="24"', "", s)
    s = re.sub(r'\sclass="[^"]*"', "", s)
    return s


DESTAQ = {norm(x) for x in it.get("fases", {}).get("destaques", [])}  # opcional: palavras em dourado
mk = [f'<div class="mn-branco"></div>']
sc = [f"// gerado por motion_branca.py · {n} cards · palavras {len(ws)}"]
# palavras
for k, (t, w) in enumerate(ws):
    t0 = max(round(t - ini, 3), 2 / 30)
    t1 = round(ws[k + 1][0] - ini, 3) if k + 1 < len(ws) else D
    cls = "mn-rodape" if t0 >= t_lista - 0.001 else "mn-palavra"
    if norm(w) in DESTAQ:  # perfil organico: palavra-chave da frase em dourado (classe .mn-ouro do base.css)
        cls += " mn-ouro"
    sty = f' style="top:{rod_top}px"' if cls == "mn-rodape" else ""
    mk.append(f'<div id="{iid}-w{k:02d}" class="{cls} {iid}-w"{sty}>{html.escape(limpa(w))}</div>')
    sc.append(f'tl.set("#{iid}-w{k:02d}", {{ visibility: "visible" }}, {t0});')
    if t1 < D:
        sc.append(f'tl.set("#{iid}-w{k:02d}", {{ visibility: "hidden" }}, {t1});')
# pilha
mk.append(f'<div class="mn-pilha" style="top:{topo}px; gap:{gap}px; width:{a.largura}px">')
for k, c in enumerate(cards):
    mk.append(f'  <div id="{iid}-c{k}" class="mn-card mn-escondido"><div class="mn-icone">{icone(c["icone"])}</div>'
              f'<div><div class="mn-titulo">{html.escape(c["titulo"])}</div><div class="mn-desc">{html.escape(c["descricao"])}</div></div></div>')
    sc.append(f'tl.fromTo("#{iid}-c{k}", {{ y: {a.subida}, opacity: 0, filter: "blur(14px)" }}, '
              f'{{ y: 0, opacity: 1, filter: "blur(0px)", duration: {a.frames}/30, ease: "expo.out", immediateRender: false, lazy: false }}, {c["t"]});')
mk.append("</div>")
# 2 quadros pretos por cima de tudo
mk.append(f'<div id="{iid}-preto" class="mn-preto"></div>')
sc.append(f'tl.set("#{iid}-preto", {{ visibility: "hidden" }}, {round(2 / 30, 4)});')

fe = max(esc, 1.3)  # ícone e letras: no mínimo 1,3× mesmo na pilha longa (o card cresce na largura)


def px(v, e=None):
    return f"{round(v * (e or esc))}px"


src = f"""<style>
.{iid}-w {{ visibility: hidden; }}
.mn-pilha .mn-card {{ height: {ch}px; padding: 0 {px(26)}; gap: {px(22)}; border-radius: {px(22)}; }}
.mn-pilha .mn-icone {{ width: {px(66, fe)}; height: {px(66, fe)}; border-radius: {px(16, fe)}; }}
.mn-pilha .mn-icone svg {{ width: {px(34, fe)}; height: {px(34, fe)}; }}
.mn-pilha .mn-titulo {{ font-size: {px(30, fe)}; }}
.mn-rodape {{ font-size: {a.rodape_px}px; line-height: 1.2; }}
.mn-pilha .mn-desc {{ font-size: {max(26, round(20 * fe))}px; margin-top: {px(6)}; }}
</style>
<markup>
{chr(10).join(mk)}
</markup>
<script>
{chr(10).join(sc)}
</script>
"""
os.makedirs(os.path.join(hf, "src"), exist_ok=True)
open(os.path.join(hf, "src", f"{iid}.html"), "w", encoding="utf-8").write(src)

# eventos para o som (tempo na sequência)
ep = os.path.join(a.pasta, "_CLAUDE", "motion", "eventos.json")
ev = [e for e in (json.load(open(ep, encoding="utf-8")) if os.path.exists(ep) else []) if e.get("item") != iid]
ev.append({"item": iid, "tempo": round(ini, 3), "tipo": "corte_para_tela_branca", "forca": "media",
           "descricao": "2 quadros pretos e entra a tela branca com a primeira palavra (troca de palco)"})
for c in cards:
    ev.append({"item": iid, "tempo": round(ini + c["t"], 3), "tipo": "card_sobe_e_trava", "forca": "leve", "duracao": 0.13,
               "descricao": f"card escuro {c['titulo']} sobe rápido de baixo e assenta seco na pilha"})
ev.append({"item": iid, "tempo": round(fim, 3), "tipo": "volta_ao_video_flash_negativo", "forca": "media",
           "descricao": "tela branca sai de uma vez com flash de negativo e volta o apresentador"})
ev.sort(key=lambda e: e["tempo"])
for k, e in enumerate(ev):
    e["id"] = f"ev{k + 1:03d}"
json.dump(ev, open(ep, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print(f"{iid}: escala {esc:.2f} (card {a.largura}×{ch}, vão {gap}) · {a.frames} quadros · {D}s · {len(ws)} palavras ({sum(1 for t, _ in ws if t - ini < t_lista)} no centro) · pilha topo {topo}px, rodapé {rod_top}px")
for c in cards:
    print(f"  card {c['titulo']:<18} {ini + c['t']:.3f}s (mapa {c['tempo']})")
