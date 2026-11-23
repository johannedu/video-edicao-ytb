"""Monta o projeto HyperFrames do vídeo a partir das cenas-fonte e do plano (um projeto, uma cena por item).

Uso: python motion_hf_build.py <pasta do vídeo>
Lê:  estado (motions.itens: id, inicio, fim; motions.plano.segurar_fim), perfil pecas/base.css,
     _CLAUDE/motion/hf/src/<id>.html com três blocos:
        <style> … </style>      CSS da cena (opcional)
        <markup> … </markup>    HTML da cena (ids SEMPRE prefixados com o id do item: mo02-card)
        <script> … </script>    tweens; a variável `tl` já existe (timeline pausada da cena)
Grava: _CLAUDE/motion/hf/compositions/<id>.html (template com fontes e peças-base injetadas) e index.html
       (raiz 1080×1920, fundo transparente, um host por item no tempo da sequência).
Tempo dentro da cena = tempo da sequência − início do item. Cada cena tem um .clip que cobre a cena toda.
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
import estado

pasta = sys.argv[1]
d = estado.ler(pasta)
hf = os.path.join(pasta, "_CLAUDE", "motion", "hf")
base_css = open(os.path.join(os.path.dirname(__file__), "..", "perfis", d["perfil"], "pecas", "base.css"), encoding="utf-8").read()
itens = d["motions"]["itens"]
segurar = float(d["motions"]["plano"].get("segurar_fim", 0) or 0)
total = round(max(i["fim"] for i in itens) + segurar, 3)


def bloco(txt, tag):
    m = re.search(rf"<{tag}>(.*?)</{tag}>", txt, re.S)
    return m.group(1).strip() if m else ""


hosts, faltam = [], []
for i, it in enumerate(itens):
    src = os.path.join(hf, "src", f"{it['id']}.html")
    dur = round(it["fim"] - it["inicio"] + (segurar if it is itens[-1] else 0), 3)
    if not os.path.exists(src):
        faltam.append(it["id"])
        continue
    t = open(src, encoding="utf-8").read()
    comp = f"""<template>
  <style>
{base_css}
{bloco(t, 'style')}
  </style>
  <div id="root" data-composition-id="{it['id']}" data-width="1080" data-height="1920">
    <div id="{it['id']}-cena" class="clip" data-start="0" data-duration="{dur}" data-track-index="0" style="position:absolute;inset:0">
{bloco(t, 'markup')}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const D = {dur};
{bloco(t, 'script')}
    window.__timelines["{it['id']}"] = tl;
  </script>
</template>
"""
    open(os.path.join(hf, "compositions", f"{it['id']}.html"), "w", encoding="utf-8").write(comp)
    hosts.append(f'      <div id="{it["id"]}" data-composition-id="{it["id"]}" data-composition-src="compositions/{it["id"]}.html" '
                 f'data-start="{it["inicio"]}" data-duration="{dur}" data-track-index="{1 + i % 2}" data-track-kind="graphics" '
                 f'data-width="1080" data-height="1920"></div>')

index = f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: transparent; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
{chr(10).join(hosts)}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(index)
print(f"index.html: {len(hosts)} cenas · duração {total}s" + (f" · sem fonte ainda: {', '.join(faltam)}" if faltam else ""))
