"""Monta o projeto HyperFrames da legenda a partir de _CLAUDE/legendas/legendas.json (uma composição só).

Uso: python legendas_hf_build.py <pasta do vídeo> [--y 1040] [--tamanho 58]
Cria _CLAUDE/legendas/hf/ (se não existir, copia o scaffold do projeto de motion: package.json, hyperframes.json)
com as fontes do perfil e escreve index.html: um bloco .clip por legenda, palavras que acendem no tempo de cada uma
(a linha toda aparece apagada e cada palavra acende quando é dita — não precisa recentralizar), palavra-chave em
Garamond itálica, resto em Creato Display branca com sombra suave. Fundo transparente; duração = a da sequência inteira (cortes + segurar_fim), igual ao montar.py,
em (N − 0,5)/30 s. Antes era o fim do último motion, o que cortava a legenda quando o motion acaba antes do vídeo (minimalista).
Render: npx --yes hyperframes@<versão> render --format mov --quality looks -o ../legendas_vNN.mov
"""
import sys, os, json, shutil, argparse, html
sys.path.insert(0, os.path.dirname(__file__))
import estado
from tempo import s2f

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--y", type=int, default=None)
ap.add_argument("--tamanho", type=int, default=None)
a = ap.parse_args()
d = estado.ler(a.pasta)

# estilo da legenda: perfis/<perfil>/pecas/legenda.json (sem o arquivo, vale o do padrao, como antes)
L = {"fonte": "CreatoDisplay-Bold.otf", "peso": 700, "tamanho": 60, "y": 1040, "cor": "#fff",
     "espacamento": "-0.01em", "apagada": 0.45,
     "sombra": "0 0 26px rgba(12,32,90,0.80), 0 2px 10px rgba(12,32,90,0.70), 0 1px 2px rgba(0,0,0,0.45)",
     "fonte_chave": "AppleGaramond-Italic.ttf"}
_lj = os.path.join(os.path.dirname(__file__), "..", "perfis", d.get("perfil", "padrao"), "pecas", "legenda.json")
if os.path.exists(_lj):
    L.update(json.load(open(_lj, encoding="utf-8")))
if a.y is None: a.y = L["y"]
if a.tamanho is None: a.tamanho = L["tamanho"]
ld = os.path.join(a.pasta, "_CLAUDE", "legendas")
hf = os.path.join(ld, "hf")
mot = os.path.join(a.pasta, "_CLAUDE", "motion", "hf")
os.makedirs(os.path.join(hf, "assets", "fonts"), exist_ok=True)
for f in ("package.json", "hyperframes.json", "meta.json"):
    if os.path.exists(os.path.join(mot, f)) and not os.path.exists(os.path.join(hf, f)):
        shutil.copy2(os.path.join(mot, f), os.path.join(hf, f))
fontes = os.path.join(os.path.dirname(__file__), "..", "..", "fontes")
CH = L.get("chave_estilo")  # perfil organico: palavra-chave em outra fonte/cor/tamanho (sem serifada), ex.:
# {"fonte": "CreatoDisplay-Black.otf", "peso": 900, "cor": "#E2B862", "escala": 1.4, "caixa": "maiuscula", "sombra": "..."}
for f in [x for x in (L["fonte"], L["fonte_chave"], CH and CH["fonte"]) if x]:
    shutil.copy2(os.path.join(fontes, f), os.path.join(hf, "assets", "fonts", f))

blocos = json.load(open(os.path.join(ld, "legendas.json"), encoding="utf-8"))["blocos"]
itens = d["motions"]["itens"]
# duração = sequência inteira (mesma conta do montar.py), não o fim do motion
n_frames = sum(s2f(s["fim"]) - s2f(s["inicio"]) for s in d["cortes"]["segmentos"])
n_frames += s2f(float(d.get("motions", {}).get("plano", {}).get("segurar_fim", 0) or 0))
total = round((n_frames - 0.5) / 30, 3)

POP = L.get("animacao") == "pop"  # palavra inteira com pop de escala (0 → ~1,15 → 1), sem fade; saída seca no fim do clip


ESTILOS = {k: dict(v) for k, v in L.get("estilos", {}).items() if isinstance(v, dict)}  # blocos
# ajuste só deste vídeo (24/11, hooks do 4x4x4: destaque mais alto por causa do plano fechado):
# "estilos": {"hook": {"y": 230}} no topo do legendas.json, mesclado por cima do perfil
for _n, _v in json.load(open(os.path.join(ld, "legendas.json"), encoding="utf-8")).get("estilos", {}).items():
    ESTILOS.setdefault(_n, {}).update(_v)
# com "estilo": "<nome>" no legendas.json (ex.: hook, oferta) mudam y, tamanho, cor,
# caixa e sombra (pedido 23/11, minimalista: hook verde maiúsculo acima da cabeça; "40% OFF" verde grande abaixo do peito).
# Opcional: "fonte"/"peso" próprios (ex.: Creato Black, "mais gordinha") e "linhas": [1, 0.55] → cada palavra do texto
# numa linha, com a escala de cada uma ("40%" grande em cima, "OFF" menor embaixo).
for e in ESTILOS.values():
    if e.get("fonte"):
        shutil.copy2(os.path.join(fontes, e["fonte"]), os.path.join(hf, "assets", "fonts", os.path.basename(e["fonte"])))


def caixa(t, c=None):
    """legenda.json "caixa": "minuscula" → tudo minúsculo, menos siglas (IA, OAB); "maiuscula" → tudo maiúsculo;
    "sem_pontuacao" tira , . ; : do fim."""
    c = c or L.get("caixa")
    if L.get("sem_pontuacao"):
        t = t.rstrip(",.;:…")
    if c == "maiuscula":
        return t.upper()
    if c == "minuscula":
        nucleo = "".join(ch for ch in t if ch.isalpha())
        if not (len(nucleo) >= 2 and nucleo.isupper()):
            t = t.lower()
    return t


marc, tw = [], []
for b in blocos:
    dur = round(b["fim"] - b["inicio"], 3)
    if dur < 1 / 30:  # palavra com duração zero na transcrição: o clip de 0 s ficava travado na tela (organico-minimalista1, 20/11)
        continue
    ws = []
    for k, w in enumerate(b["palavras"]):
        eh_chave = b.get("chave") == k
        cls = "w k" if (eh_chave and CH) else ("w g" if (eh_chave and L["fonte_chave"]) else "w")
        txt = caixa(w["t"], ESTILOS.get(b.get("estilo"), {}).get("caixa"))
        if eh_chave and CH and CH.get("caixa") == "maiuscula":
            txt = txt.upper()
        esc = ESTILOS.get(b.get("estilo"), {}).get("linhas")
        if esc:  # uma linha por palavra, cada uma na sua escala
            partes = txt.split()
            txt_html = "".join(f'<span style="display:block;font-size:{esc[min(i, len(esc) - 1)]}em">{html.escape(p)}</span>'
                               for i, p in enumerate(partes))
        else:
            txt_html = html.escape(txt)
        ws.append(f'<span id="{b["id"]}-w{k}" class="{cls}">{txt_html}</span>')
        t = round(w["ini"] - b["inicio"], 3)
        if not POP:
            tw.append(f'tl.fromTo("#{b["id"]}-w{k}", {{ opacity: {L["apagada"]}, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.12, ease: "power3.out", immediateRender: false }}, {b["inicio"] + max(0, t):.3f});')
    ecls = (" e-" + b["estilo"]) if b.get("estilo") in ESTILOS else ""
    marc.append(f'      <div id="{b["id"]}" class="clip bloco{ecls}" data-start="{b["inicio"]}" data-duration="{dur}" data-track-index="1">'
                f'<div id="{b["id"]}-in" class="linha">{" ".join(ws)}</div></div>')
    ent = ESTILOS.get(b.get("estilo"), {}).get("entrada")
    if ent == "sobe":  # sobe de baixo até o lugar, sem pop (pedido 23/11, "40% OFF" do minimalista)
        tw.append(f'tl.fromTo("#{b["id"]}-in", {{ y: 160, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.4, ease: "power3.out" }}, {b["inicio"]:.3f});')
    elif POP:  # 0 → 1,15 em ~3,5 quadros, assenta em 1 até o quadro ~7,5 (30 fps); depois estática
        tw.append(f'tl.fromTo("#{b["id"]}-in", {{ scale: 0 }}, {{ scale: 1.15, duration: 0.117, ease: "power2.out" }}, {b["inicio"]:.3f});')
        tw.append(f'tl.to("#{b["id"]}-in", {{ scale: 1, duration: 0.133, ease: "sine.inOut" }}, {b["inicio"] + 0.117:.3f});')
    else:
        tw.append(f'tl.fromTo("#{b["id"]}-in", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.12, ease: "power3.out" }}, {b["inicio"]:.3f});')

css_estilos = "\n".join(
    f'      .e-{n} {{ top: {e.get("y", a.y)}px; }} .e-{n} .linha {{ font-size: {e.get("tamanho", a.tamanho)}px; color: {e.get("cor", L["cor"])};'
    f' text-shadow: {e.get("sombra", L["sombra"])}; letter-spacing: {e.get("espacamento", L["espacamento"])};'
    f'{(" font-family: E" + n + ", sans-serif; font-weight: " + str(e.get("peso", 900)) + ";") if e.get("fonte") else ""}'
    f'{(" line-height: " + str(e["altura_linha"]) + ";") if e.get("altura_linha") else ""} }}'
    + ((f'\n      @font-face {{ font-family: "E{n}"; src: url("assets/fonts/{os.path.basename(e["fonte"])}"); font-weight: {e.get("peso", 900)}; }}')
       if e.get("fonte") else "")
    for n, e in ESTILOS.items())

idx = f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Creato"; src: url("assets/fonts/{L["fonte"]}"); font-weight: {L["peso"]}; }}
      {('@font-face { font-family: "Garamond"; src: url("assets/fonts/' + L["fonte_chave"] + '"); font-style: italic; }') if L["fonte_chave"] else ""}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: transparent; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
      .bloco {{ position: absolute; left: 90px; right: 90px; top: {a.y}px; text-align: center; }}
      .linha {{ font-family: "Creato", sans-serif; font-weight: {L["peso"]}; font-size: {a.tamanho}px; line-height: {L.get("altura_linha", 1.15)}; color: {L["cor"]};
               letter-spacing: {L["espacamento"]}; text-shadow: {L["sombra"]}; transform-origin: 50% 50%; }}
      .w {{ display: inline-block; opacity: {1 if POP else L["apagada"]}; }}
      {('@font-face { font-family: "Chave"; src: url("assets/fonts/' + CH["fonte"] + '"); font-weight: ' + str(CH.get("peso", 900)) + '; }') if CH else ""}
      {('.k { font-family: "Chave", sans-serif; font-weight: ' + str(CH.get("peso", 900)) + '; color: ' + CH["cor"] + '; font-size: ' + str(CH.get("escala", 1.4)) + 'em; letter-spacing: ' + CH.get("espacamento", "-0.01em") + '; text-shadow: ' + CH.get("sombra", L["sombra"]) + '; }') if CH else ""}
{css_estilos}
      .g {{ font-family: "Garamond", serif; font-style: italic; font-weight: 400; font-size: 1.22em; letter-spacing: 0; padding: 0 0.04em; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
{chr(10).join(marc)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join('      ' + t for t in tw)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(idx)
print(f"legendas: {len(blocos)} blocos · duração {total}s · {hf}")
