"""Texto em volta da cabeça (CTAs do lote 4x4, ref. referencia-texto-em-volta.mp4): gera 2 projetos HyperFrames
(camada ATRÁS e camada FRENTE da pessoa) a partir de _CLAUDE/motion/texto_volta.json.

Uso: python motion_texto_volta.py <pasta do vídeo>
Spec (texto_volta.json):
  {"cabeca": {"x": 520, "topo": 447},         # centro x e topo do cabelo (mediana das máscaras do recorte)
  Layout (Johann/ref): arco largo na faixa escura da janela (topo do arco = topo−150, raio 800, no máx. 50°);
  palavra grande logo abaixo, atrás do topo da cabeça (base das letras = topo+30, até 130 px): só a base das letras do meio fica atrás do cabelo.
   "botao": {"inicio": 5.6, "y": 1240},        # botão "Clique no link ↓" (fica até o fim)
   "grupos": [{"id": "mo01", "inicio": 0.1, "fim": 1.2,
               "el": [{"t": "arco|grande|frente|frente_grande", "txt": "pra dar esse", "n": 3,
                       "cor": "branco|azul", "camada": "atras|frente", "y": opc, "size": opc}, ...]}]}
  Elementos em ordem de fala; cada um consome `n` palavras da transcrição (n padrão = nº de palavras de txt);
  cada palavra entra (cai) no tempo dela; o grupo some seco no `fim`. txt pode trocar a grafia (Lakra → LAQUILA).
Grava: _CLAUDE/motion/hf_atras/ e hf_frente/ (index.html + fontes) e _CLAUDE/motion/eventos.json.
"""
import sys, os, json, math, shutil, re, unicodedata
from PIL import ImageFont
sys.path.insert(0, os.path.dirname(__file__))
import estado

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FONTE = os.path.join(RAIZ, "fontes", "HelveticaNeue Bold.ttf")
AZUL, BRANCO = "#0150F0", "#FFFFFF"
VER = "0.9.85"
PAD = {"arco": dict(size=64, camada="frente", cor="branco"),
       "grande": dict(size=130, camada="atras", cor="azul"),
       "frente": dict(size=72, camada="frente", cor="branco", y=1080),
       "frente_grande": dict(size=170, camada="frente", cor="branco", y=1050)}
RAIO, LARG = 800, 840

pasta = sys.argv[1]
d = estado.ler(pasta)
spec = json.load(open(os.path.join(pasta, "_CLAUDE", "motion", "texto_volta.json"), encoding="utf-8"))
seg = d["cortes"]["segmentos"][0]
ini_seg = seg["inicio"]
pal = json.load(open(os.path.join(pasta, "_CLAUDE", "transcricao", "palavras.json"), encoding="utf-8"))
ids = [p["id"] for p in pal]
pal = pal[ids.index(seg["de"]): ids.index(seg["ate"]) + 1]
pal = [p for p in pal if not p.get("evento")]
total = round(seg["fim"] - seg["inicio"], 4)
hx, topo = spec["cabeca"]["x"], spec["cabeca"]["topo"]
hy = topo - 150 + RAIO          # centro do arco


def fonte(s):
    return ImageFont.truetype(FONTE, s)


def larg(txt, s, track=-0.03):
    return fonte(s).getlength(txt) + track * s * max(len(txt) - 1, 0)


k = 0  # índice da próxima palavra falada
html = {"atras": [], "frente": []}
js = {"atras": [], "frente": []}
eventos = []
for g in spec["grupos"]:
    gid = g["id"]
    for c in html:
        html[c].append(f'<div id="{gid}" class="grp">')
    for ei, e in enumerate(g["el"]):
        o = {**PAD[e["t"]], **e}
        palavras = o["txt"].split()
        destaque = [w.startswith("*") for w in palavras]          # *palavra* = azul
        o["txt"] = o["txt"].replace("*", "")
        palavras = o["txt"].split()
        n = o.get("n", len(palavras))
        falados = [round(p["inicio"] - ini_seg, 3) for p in pal[k:k + n]]
        k += n
        m = len(palavras)
        if m <= n:   # menos palavras na tela que na fala: cada uma no tempo da falada correspondente
            tempos = [falados[min(n - 1, round(i * n / m))] for i in range(m)]
        else:        # palavras de tela a mais: as extras entram com a última falada
            tempos = falados + [falados[-1]] * (m - n)
        tempos = [max(t, g["inicio"]) for t in tempos]
        cor = AZUL if o["cor"] == "azul" else BRANCO
        cam = o["camada"]
        s = o["size"]
        sombra = "0 4px 16px rgba(0,0,0,.55)"
        pid = f"{gid}-e{ei}"
        if e["t"] == "arco":
            txt = o["txt"].upper()
            while larg(txt, s) > math.radians(50) * RAIO and s > 40:
                s -= 2
            f = fonte(s)
            tr = -0.03 * s
            L = larg(txt, s)
            pos, letras = 0.0, []
            for ch in txt:
                w = f.getlength(ch)
                cx = pos + w / 2
                th = (cx - L / 2) / RAIO
                letras.append((ch, hx + RAIO * math.sin(th), hy - RAIO * math.cos(th), math.degrees(th)))
                pos += w + tr
            # agrupa as letras por palavra
            wi, partes, atual = 0, [], []
            for ch, x, y, a in letras:
                if ch == " ":
                    partes.append(atual); atual = []
                    continue
                atual.append((ch, x, y, a))
            partes.append(atual)
            for wi, letras_w in enumerate(partes):
                spans = "".join(f'<span class="l" style="left:{x:.1f}px;top:{y:.1f}px;transform:translate(-50%,-50%) rotate({a:.2f}deg)">{ch}</span>'
                                for ch, x, y, a in letras_w)
                cw = AZUL if destaque[wi] else cor
                html[cam].append(f'<div id="{pid}-w{wi}" class="w" style="font-size:{s}px;color:{cw};text-shadow:{sombra}">{spans}</div>')
                js[cam].append((f"#{pid}-w{wi}", tempos[wi]))
        else:
            txt = o["txt"].upper() if e["t"] in ("grande", "frente_grande") else o["txt"]
            while larg(txt, s) > LARG and s > 30:
                s -= 2
            # palavra grande: a base das letras fica sempre em topo+30 (só a ponta das letras do meio passa atrás do cabelo)
            y = o["y"] if "y" in o else topo + 30 - 0.36 * s
            x = min(max(o.get("x", hx), 120 + larg(txt, s) / 2), 960 - larg(txt, s) / 2)
            # palavras lado a lado numa linha centrada: mede cada uma para posicionar
            f = fonte(s)
            esp = f.getlength(" ")
            ws = [larg(w, s) for w in txt.split()]
            L = sum(ws) + esp * (len(ws) - 1)
            px = x - L / 2
            for wi, (w, wl) in enumerate(zip(txt.split(), ws)):
                html[cam].append(f'<div id="{pid}-w{wi}" class="w t-{e["t"]}" style="left:{px:.1f}px;top:{y:.1f}px;font-size:{s}px;color:{AZUL if destaque[wi] else cor};'
                                 f'text-shadow:{sombra}">{w}</div>')
                js[cam].append((f"#{pid}-w{wi}", tempos[wi]))
                px += wl + esp
        eventos.append({"item": gid, "tempo": tempos[0], "tipo": "palavra cai" if e["t"] != "grande" else "palavra grande atrás",
                        "forca": "forte" if e["t"] in ("grande", "frente_grande") else "leve", "descricao": o["txt"]})
    for c in html:
        html[c].append("</div>")
        js[c].append((f"#{gid}", -g["fim"]))  # negativo = sair no tempo

b = spec["botao"]
html["frente"].append(f'<div id="botao" class="botao" style="top:{b["y"]}px"><span>Clique no link</span>'
                      '<svg width="34" height="40" viewBox="0 0 34 40"><path d="M17 3v30M5 22l12 12 12-12" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')
eventos.append({"item": "botao", "tempo": b["inicio"], "tipo": "botão sobe", "forca": "media", "descricao": "Clique no link ↓, pulsa até o fim"})

CSS = f"""
@font-face {{ font-family: "HN"; src: url("assets/fonts/HelveticaNeue-Bold.ttf"); font-weight: 700; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:transparent; }}
#root {{ position:relative; width:100%; height:100%; font-family:"HN", sans-serif; font-weight:700; }}
.grp {{ position:absolute; inset:0; }}
.w {{ position:absolute; inset:0; opacity:0; letter-spacing:-0.03em; line-height:1; white-space:nowrap; }}
.w.t-grande, .w.t-frente, .w.t-frente_grande {{ inset:auto; transform:translateY(-50%); }}
.w.t-grande {{ letter-spacing:-0.045em; }}
.l {{ position:absolute; display:block; line-height:1; }}
.botao {{ position:absolute; left:50%; transform:translate(-50%,-50%); opacity:0; display:flex; align-items:center; gap:18px;
  background:{AZUL}; color:#fff; font-size:50px; letter-spacing:-0.02em; padding:26px 52px; border-radius:999px;
  box-shadow:0 10px 30px rgba(0,0,0,.35); white-space:nowrap; }}
"""


def tl_js(itens, botao):
    out = []
    for sel, t in itens:
        if t < 0:
            out.append(f'tl.set("{sel}", {{opacity:0}}, {-t});')
        else:
            out.append(f'tl.fromTo("{sel}", {{opacity:0, y:-70, filter:"blur(10px)"}}, {{opacity:1, y:0, filter:"blur(0px)", duration:0.2, ease:"expo.out", immediateRender:false}}, {t});')
    if botao:
        bi = b["inicio"]
        out.append(f'tl.fromTo("#botao", {{opacity:0, y:90}}, {{opacity:1, y:0, duration:0.3, ease:"expo.out", immediateRender:false}}, {bi});')
        t, i = bi + 0.45, 0
        while t + 0.7 < total:
            out.append(f'tl.to("#botao", {{scale:1.07, duration:0.35, ease:"sine.inOut", yoyo:true, repeat:1}}, {t:.3f});')
            t += 0.9
    out.append(f'tl.set({{}}, {{}}, {total});')
    return "\n      ".join(out)


for cam in ("atras", "frente"):
    hf = os.path.join(pasta, "_CLAUDE", "motion", f"hf_{cam}")
    os.makedirs(os.path.join(hf, "assets", "fonts"), exist_ok=True)
    shutil.copy(FONTE, os.path.join(hf, "assets", "fonts", "HelveticaNeue-Bold.ttf"))
    json.dump({"name": f"hf_{cam}", "private": True, "type": "module"}, open(os.path.join(hf, "package.json"), "w"))
    json.dump({"id": f"hf_{cam}", "name": f"hf_{cam}"}, open(os.path.join(hf, "meta.json"), "w"))
    json.dump({"paths": {"blocks": "compositions", "assets": "assets"}}, open(os.path.join(hf, "hyperframes.json"), "w"))
    corpo = "\n      ".join(html[cam])
    page = f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
      <div id="cena" class="clip" data-start="0" data-duration="{total}" data-track-index="0" style="position:absolute;inset:0">
      {corpo}
      </div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {tl_js(js[cam], cam == "frente")}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(page)

json.dump(sorted(eventos, key=lambda e: e["tempo"]), open(os.path.join(pasta, "_CLAUDE", "motion", "eventos.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"palavras usadas {k}/{len(pal)} · duração {total}s · hf_atras/hf_frente gerados")
if k != len(pal):
    print("AVISO: o nº de palavras do spec não bate com a fala")
