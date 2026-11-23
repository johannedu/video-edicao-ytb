"""Gera a cena-fonte da HEADLINE de notícia (perfil organico): caixa preta acima da cabeça, texto branco em caixa alta,
palavras entre *asteriscos* em vermelho, emoji de sirene na frente.

Uso: python motion_headline.py <pasta do vídeo> [--id mo01]   (sem --id: todos os itens com palco "headline")
Item no mapa (motions.itens):
  {"id": "mo01", "palco": "headline", "inicio": 0, "fim": 4.2,
   "headline": {"texto": "ENTENDA A *PEGADINHA* NA ESCALA 5x2!", "emoji": "🚨", "linhas": ["...", "..."] (opcional),
                "saida": "sobe" | "fica"}}
  - "linhas": quebra manual (cada string uma linha, com os mesmos *asteriscos*); sem ela, o navegador quebra sozinho.
  - "saida": "sobe" (gancho: sobe e some nos últimos 5 quadros) ou "fica" (CTA: fica até o fim).
Regras (estilo-motion do organico §1): já visível no quadro 0 com pop (0,85 → 1,04 → 1 em 6 quadros);
sirene pulsa (1 → 1,18 → 1) a cada ~0,8 s.
Grava: _CLAUDE/motion/hf/src/<id>.html e os eventos do item em _CLAUDE/motion/eventos.json (para o som).
"""
import sys, os, re, json, argparse, html
sys.path.insert(0, os.path.dirname(__file__))
import estado

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--id", default=None)
a = ap.parse_args()
d = estado.ler(a.pasta)
hf = os.path.join(a.pasta, "_CLAUDE", "motion", "hf")
itens = [i for i in d["motions"]["itens"] if (i["id"] == a.id if a.id else i.get("palco") == "headline")]
if not itens:
    raise SystemExit("nenhum item de headline no mapa")


EMO = os.path.join(os.path.dirname(__file__), "..", "perfis", d.get("perfil", "organico"), "pecas", "emoji")


def emoji_svg(e):
    """emoji → SVG do Twemoji (CC-BY 4.0) em pecas/emoji/<código>.svg, inline: o render não tem fonte de emoji colorida."""
    out = []
    for ch in e:
        cp = f"{ord(ch):x}"
        if cp in ("fe0f", "200d"):
            continue
        f = os.path.join(EMO, f"{cp}.svg")
        if not os.path.exists(f):
            raise SystemExit(f"falta o SVG do emoji {ch} ({cp}) em {EMO}")
        out.append(open(f, encoding="utf-8").read().strip())
    return "".join(out)


def marca(t):
    t = html.escape(t)
    return re.sub(r"\*(.+?)\*", r'<span class="og-red">\1</span>', t)


ep = os.path.join(a.pasta, "_CLAUDE", "motion", "eventos.json")
ev_todos = json.load(open(ep, encoding="utf-8")) if os.path.exists(ep) else []
for it in itens:
    iid, H = it["id"], it["headline"]
    D = round(it["fim"] - it["inicio"], 3)
    linhas = H.get("linhas") or [H["texto"]]
    emoji = H.get("emoji", "🚨")
    corpo = "<br>".join(marca(l) for l in linhas)
    # cada linha cabe inteira (sem quebra do navegador): Creato Black caixa alta ≈ 0,64 em por letra; 58 px no máximo
    maior = max(len(l.replace("*", "")) for l in linhas) + 1.6  # + sirene
    fs = min(58, int(890 / (maior * 0.64)))
    mk = (f'<div class="og-wrap"><div id="{iid}-box" class="og-head"><div class="og-head-txt" style="font-size:{fs}px; white-space:nowrap">'
          f'<span id="{iid}-emo" class="og-emoji">{emoji_svg(emoji)}</span>{corpo}</div></div></div>')
    sc = [f"// gerado por motion_headline.py · saida {H.get('saida', 'sobe')}",
          f'tl.fromTo("#{iid}-box", {{ scale: 0.85, opacity: 1 }}, {{ scale: 1.04, duration: 0.1, ease: "power2.out" }}, 0);',
          f'tl.to("#{iid}-box", {{ scale: 1, duration: 0.1, ease: "sine.inOut" }}, 0.1);']
    # sirene pulsando a cada 0,8 s
    t = 0.0
    while t + 0.3 < D:
        sc.append(f'tl.fromTo("#{iid}-emo", {{ scale: 1 }}, {{ scale: 1.18, duration: 0.12, ease: "power2.out", immediateRender: false }}, {t:.2f});')
        sc.append(f'tl.to("#{iid}-emo", {{ scale: 1, duration: 0.16, ease: "sine.inOut" }}, {t + 0.12:.2f});')
        t += 0.8
    if H.get("saida", "sobe") == "sobe":
        sc.append(f'tl.to("#{iid}-box", {{ y: -140, opacity: 0, duration: {5/30:.4f}, ease: "power3.in" }}, {max(0, D - 5/30):.3f});')
    src = f"""<style>

</style>
<markup>
{mk}
</markup>
<script>
{chr(10).join(sc)}
</script>
"""
    os.makedirs(os.path.join(hf, "src"), exist_ok=True)
    open(os.path.join(hf, "src", f"{iid}.html"), "w", encoding="utf-8").write(src)
    ev_todos = [e for e in ev_todos if e.get("item") != iid]
    ev_todos.append({"item": iid, "tempo": round(it["inicio"], 3), "tipo": "headline_entra", "forca": "forte",
                     "descricao": f"headline de notícia entra com pop e sirene: {H['texto']}"})
    if H.get("saida", "sobe") == "sobe":
        ev_todos.append({"item": iid, "tempo": round(it["fim"] - 5 / 30, 3), "tipo": "headline_sai_para_cima", "forca": "leve",
                         "duracao": round(5 / 30, 3), "descricao": "headline sobe e some"})
    print(f"{iid}: headline {it['inicio']}–{it['fim']}s · {' / '.join(linhas)} · saída {H.get('saida', 'sobe')}")

ev_todos.sort(key=lambda e: e["tempo"])
for k, e in enumerate(ev_todos):
    e["id"] = f"ev{k + 1:03d}"
json.dump(ev_todos, open(ep, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
