"""Caixinha Laquila Advogados (30/11/2026): gera plano.json + fontes HyperFrames (hf/src/moNN.html) de um vídeo caixinha
nas cores do Grupo Laquila (preto #0B0B0C, dourado #C9A13B, off-white #F4F1EA), a partir de uma especificação curta.

Uso: python caixinha_laquila.py <pasta do vídeo> <spec.json>
spec: {"itens": [
   {"tipo":"caixa", "pergunta":"...", "ate":"mesmo?"},                       # do 0 até o fim da palavra (ou "fim": seg)
   {"tipo":"dias", "de":"jornada", "ate_corte":true, "folga":["SÁB","DOM"], "acende":{"DOM":"domingos"}},
   {"tipo":"horas", "pills":[{"txt":"44h","sub":"hoje","em":"quarenta"}, ...], "ate_corte":true},
   {"tipo":"selo", "txt":"+100", "sub":"descansos que não aconteceram", "em":"100"},
   {"tipo":"lista", "chips":[{"txt":"print","em":"print"}, ...], "resultado":{"txt":"ASSÉDIO MORAL","em":"Assédio"}}
 ]}
Palavras: "texto" ou "texto#n" (n-ésima ocorrência) ou "texto>12.0" (primeira depois de 12 s da sequência).
O item começa na 1ª palavra (−0,1 s) ou em "de"; termina no corte seguinte à última palavra + 1,2 s (mín.), ou em "fim".
Peças só no palco 1 (sobre ele, faixa y 1120–1330), sem trocar de tela; legenda normal (y 1000).
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(__file__))
from tempo import s2f, f2s
import estado

pasta, specp = sys.argv[1], sys.argv[2]
d = estado.ler(pasta)
spec = json.load(open(specp, encoding="utf-8"))
pal = json.load(open(os.path.join(pasta, "_CLAUDE", "transcricao", "palavras.json"), encoding="utf-8"))

# palavras no tempo da sequência
seq, cortes, off = [], [], 0
for s in d["cortes"]["segmentos"]:
    for p in pal:
        if p["voz"] == "P" and not p.get("evento") and p["inicio"] >= s["inicio"] - 0.02 and p["fim"] <= s["fim"] + 0.05:
            seq.append({"t": round(f2s(off) + p["inicio"] - s["inicio"], 3), "f": round(f2s(off) + p["fim"] - s["inicio"], 3),
                        "w": re.sub(r"[^\wÀ-ú]", "", p["texto"]).lower()})
    off += s2f(s["fim"]) - s2f(s["inicio"])
    cortes.append(f2s(off))
TOTAL = cortes[-1]


def acha(chave, depois=0.0):
    n, m = 1, re.match(r"(.+)#(\d+)$", chave)
    if m:
        chave, n = m.group(1), int(m.group(2))
    m = re.match(r"(.+)>([\d.]+)$", chave)
    if m:
        chave, depois = m.group(1), max(depois, float(m.group(2)))
    alvo = re.sub(r"[^\wÀ-ú]", "", chave).lower()
    achados = [w for w in seq if w["w"] == alvo and w["t"] >= depois - 0.001]
    if len(achados) < n:
        raise SystemExit(f"palavra não achada: {chave} (depois de {depois})")
    return achados[n - 1]


def corte_apos(t, minimo=1.2):
    for c in cortes:
        if c >= t + minimo - 0.001:
            return c
    return TOTAL


CSS = """
@font-face { font-family:"CRX"; src:url("assets/fonts/CreatoDisplay-ExtraBold.otf"); }
@font-face { font-family:"CRB"; src:url("assets/fonts/CreatoDisplay-Bold.otf"); }
@font-face { font-family:"PF"; src:url("assets/fonts/PlayfairDisplay-SemiBoldItalic.ttf"); }
.lq { position:absolute; inset:0; }
.cx { position:absolute; left:150px; top:110px; width:780px; border-radius:30px; overflow:hidden; background:#F4F1EA;
  border:3px solid #C9A13B; box-shadow:0 14px 36px rgba(0,0,0,.35); opacity:0; }
.cx-topo { height:112px; background:#0B0B0C; color:#F4F1EA; font-family:"HN"; font-size:38px; display:flex; align-items:center;
  justify-content:center; gap:16px; border-bottom:3px solid #C9A13B; }
.cx-topo i { width:14px; height:14px; border-radius:50%; background:#C9A13B; display:block; }
.cx-p { padding:40px 52px 44px; font-family:"HN"; font-size:50px; line-height:1.12; color:#0B0B0C; letter-spacing:-.02em; }
.faixa { position:absolute; left:80px; right:80px; top:1100px; display:flex; align-items:center; justify-content:center;
  flex-wrap:wrap; gap:18px 22px; }
.pill { background:linear-gradient(100deg,#1C1A16,#0B0B0C); border:2px solid rgba(217,178,90,.55); border-radius:34px;
  padding:16px 32px; text-align:center; box-shadow:0 12px 28px rgba(0,0,0,.35); opacity:0; position:relative; }
.pill b { display:block; font-family:"CRX"; font-size:80px; line-height:1; color:#F4F1EA; }
.pill small { display:block; font-family:"CRB"; font-size:28px; color:#D9B25A; margin-top:8px; letter-spacing:.06em; text-transform:uppercase; }
.pill .risco { position:absolute; left:22px; right:22px; top:54px; height:6px; background:#C9A13B; border-radius:3px; transform:scaleX(0); transform-origin:left; }
.pill.ouro { background:#F4F1EA; border-color:#C9A13B; }
.pill.ouro b { color:#0B0B0C; } .pill.ouro small { color:#A8862F; }
.seta { font-family:"PF"; font-size:76px; color:#D9B25A; text-shadow:0 2px 12px rgba(0,0,0,.45); opacity:0; }
.dia { width:112px; height:118px; border-radius:26px; background:linear-gradient(160deg,#1C1A16,#0B0B0C); border:2px solid rgba(217,178,90,.45);
  display:flex; flex-direction:column; align-items:center; justify-content:center; font-family:"CRX"; font-size:34px; color:#F4F1EA;
  box-shadow:0 10px 24px rgba(0,0,0,.35); opacity:0; }
.dia.folga { background:#F4F1EA; border-color:#C9A13B; color:#0B0B0C; }
.dia small { font-family:"CRB"; font-size:24px; letter-spacing:.08em; color:#D9B25A; margin-top:6px; text-transform:uppercase; }
.dia.folga small { color:#A8862F; }
.chip { display:flex; align-items:center; gap:16px; background:linear-gradient(100deg,#1C1A16,#0B0B0C); border:2px solid rgba(217,178,90,.55);
  border-radius:28px; padding:18px 28px 18px 20px; font-family:"CRB"; font-size:38px; color:#F4F1EA; box-shadow:0 10px 24px rgba(0,0,0,.35); opacity:0; }
.chip i { width:44px; height:44px; border-radius:50%; background:#C9A13B; display:flex; align-items:center; justify-content:center; flex:none; }
.chip i svg { width:26px; height:26px; }
.compacta { gap:14px 16px; left:50px; right:50px; }
.compacta .chip { font-size:33px; padding:15px 22px 15px 16px; gap:12px; }
.compacta .chip i { width:38px; height:38px; }
.res { position:absolute; left:0; right:0; top:1110px; display:flex; justify-content:center; }
.res .pill b { font-size:76px; }
"""
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="#0B0B0C" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
POP = '{ opacity: 0, y: 26, scale: .92 }, { opacity: 1, y: 0, scale: 1, duration: .32, ease: "back.out(1.6)", immediateRender: false }'


def saida(sel, fim, ini):
    return f'tl.to({sel}, {{ opacity: 0, y: 14, duration: .22, ease: "power2.in", immediateRender: false }}, {max(fim - ini - 0.22, 0.4):.3f});'


itens, n = [], 0
for it in spec["itens"]:
    n += 1
    mid = f"mo{n:02d}"
    js, html, gat = [], [], []
    tipo = it["tipo"]
    if tipo == "caixa":
        ini = 0.0
        fim = it.get("fim") or corte_apos(acha(it["ate"])["f"], 0.0)
        html.append(f'<div class="cx" id="{mid}-cx"><div class="cx-topo"><i></i>Faça uma pergunta</div><div class="cx-p">{it["pergunta"]}</div></div>')
        js.append(f'tl.fromTo("#{mid}-cx", {{ opacity: 0, scale: .96, y: -10 }}, {{ opacity: 1, scale: 1, y: 0, duration: .28, ease: "expo.out", immediateRender: false }}, 0.03);')
        js.append(f'tl.to("#{mid}-cx", {{ opacity: 0, y: -24, duration: .3, ease: "power2.in", immediateRender: false }}, {fim - 0.33:.3f});')
        gat.append({"palavra": "(caixinha)", "tempo": 0.03})
        ideia = "caixinha de perguntas Laquila enquanto ele lê"
    else:
        if tipo == "dias":
            w0 = acha(it["de"])
            ini = round(w0["t"] - 0.1, 3)
            folga, acende = it.get("folga", []), it.get("acende", {})
            dias = ["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"]
            html.append('<div class="faixa" style="gap:10px; flex-wrap:nowrap">' + "".join(
                f'<div class="dia{" folga" if d_ in folga else ""}" id="{mid}-d{i}">{d_}<small>{"folga" if d_ in folga else ""}</small></div>'
                for i, d_ in enumerate(dias)) + "</div>")
            for i, d_ in enumerate(dias):
                js.append(f'tl.fromTo("#{mid}-d{i}", {POP}, {0.05 + i * 0.07:.3f});')
            ult = w0["f"]
            for d_, palavra in acende.items():
                w = acha(palavra, w0["t"])
                i = dias.index(d_)
                js.append(f'tl.to("#{mid}-d{i}", {{ backgroundColor: "#F4F1EA", color: "#0B0B0C", borderColor: "#C9A13B", scale: 1.12, duration: .25, ease: "back.out(2)", immediateRender: false }}, {w["t"] - ini:.3f});')
                gat.append({"palavra": palavra, "tempo": w["t"]})
                ult = max(ult, w["f"])
            fim = it.get("fim") or corte_apos(ult)
            ideia = "dias da semana: trabalho x folga"
        elif tipo == "horas":
            ws = [acha(p["em"], 0) if i == 0 else None for i, p in enumerate(it["pills"])]
            t = ws[0]["t"]
            for i, p in enumerate(it["pills"]):
                if i:
                    ws[i] = acha(p["em"], ws[i - 1]["t"] + 0.01)
            ini = round(ws[0]["t"] - 0.1, 3)
            partes = []
            for i, p in enumerate(it["pills"]):
                if i:
                    partes.append(f'<div class="seta" id="{mid}-s{i}">→</div>')
                cls = " ouro" if i == len(it["pills"]) - 1 and len(it["pills"]) > 1 else ""
                partes.append(f'<div class="pill{cls}" id="{mid}-p{i}"><b>{p["txt"]}</b><small>{p["sub"]}</small><div class="risco" id="{mid}-r{i}"></div></div>')
            html.append(f'<div class="faixa" style="gap:20px">{"".join(partes)}</div>')
            for i, w in enumerate(ws):
                tt = w["t"] - ini
                if i:
                    js.append(f'tl.fromTo("#{mid}-s{i}", {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: .25, ease: "power2.out", immediateRender: false }}, {tt - 0.12:.3f});')
                    if i == 1:  # só o valor antigo (hoje) é riscado
                        js.append(f'tl.to("#{mid}-r0", {{ scaleX: 1, duration: .25, ease: "power2.out", immediateRender: false }}, {tt:.3f});')
                        js.append(f'tl.to("#{mid}-p0", {{ opacity: .55, duration: .25, immediateRender: false }}, {tt:.3f});')
                js.append(f'tl.fromTo("#{mid}-p{i}", {POP}, {tt:.3f});')
                gat.append({"palavra": it["pills"][i]["em"], "tempo": w["t"]})
            fim = it.get("fim") or corte_apos(ws[-1]["f"])
            ideia = "horas: " + " → ".join(p["txt"] for p in it["pills"])
        elif tipo == "selo":
            w = acha(it["em"], it.get("depois", 0))
            ini = round(w["t"] - 0.1, 3)
            cls = " ouro" if it.get("ouro") else ""
            html.append(f'<div class="faixa"><div class="pill{cls}" id="{mid}-p"><b>{it["txt"]}</b><small>{it["sub"]}</small></div></div>')
            js.append(f'tl.fromTo("#{mid}-p", {POP}, 0.1);')
            gat.append({"palavra": it["em"], "tempo": w["t"]})
            fim = it.get("fim") or corte_apos(w["f"], it.get("min", 1.5))
            ideia = f"selo {it['txt']} · {it['sub']}"
        elif tipo == "lista":
            ws, dep = [], it.get("depois", 0)
            for c in it["chips"]:
                w = acha(c["em"], dep)
                ws.append(w)
                dep = w["t"] + 0.01
            ini = round(ws[0]["t"] - 0.1, 3)
            html.append(f'<div class="faixa{" compacta" if len(it["chips"]) > 3 else ""}" id="{mid}-f">' + "".join(
                f'<div class="chip" id="{mid}-c{i}"><i>{CHECK}</i>{c["txt"]}</div>' for i, c in enumerate(it["chips"])) + "</div>")
            for i, w in enumerate(ws):
                js.append(f'tl.fromTo("#{mid}-c{i}", {POP}, {w["t"] - ini:.3f});')
                gat.append({"palavra": it["chips"][i]["em"], "tempo": w["t"]})
            ult = ws[-1]["f"]
            if it.get("resultado"):
                r = it["resultado"]
                w = acha(r["em"], ws[-1]["t"])
                html.append(f'<div class="res"><div class="pill ouro" id="{mid}-r"><b>{r["txt"]}</b><small>{r.get("sub","")}</small></div></div>')
                js.append(f'tl.to("#{mid}-f", {{ opacity: 0, y: 30, duration: .2, ease: "power2.in", immediateRender: false }}, {w["t"] - ini - 0.15:.3f});')
                js.append(f'tl.fromTo("#{mid}-r", {{ opacity: 0, scale: .7 }}, {{ opacity: 1, scale: 1, duration: .35, ease: "back.out(2)", immediateRender: false }}, {w["t"] - ini:.3f});')
                gat.append({"palavra": r["em"], "tempo": w["t"]})
                ult = w["f"]
            fim = it.get("fim") or corte_apos(ult)
            ideia = "lista: " + " / ".join(c["txt"] for c in it["chips"]) + (f" = {it['resultado']['txt']}" if it.get("resultado") else "")
        js.append(saida(f'"#{mid} .lq-in"', fim, ini))
        html = [f'<div class="lq-in">{"".join(html)}</div>']
    fim = round(fim, 3)
    if itens and ini < itens[-1]["fim"]:
        raise SystemExit(f"{mid} começa ({ini}) antes do fim de {itens[-1]['id']} ({itens[-1]['fim']})")
    src = f"<style>\n{CSS if n == 1 else ''}\n#{mid}-cena {{ }}\n</style>\n<markup>\n<div class=\"lq\" id=\"{mid}\">\n" + "\n".join(html) + "\n</div>\n</markup>\n<script>\n" + "\n".join(js) + "\n</script>\n"
    os.makedirs(os.path.join(pasta, "_CLAUDE", "motion", "hf", "src"), exist_ok=True)
    open(os.path.join(pasta, "_CLAUDE", "motion", "hf", "src", f"{mid}.html"), "w", encoding="utf-8").write(src)
    itens.append({"id": mid, "inicio": round(ini, 3), "fim": fim, "palco": 1, "legenda": "normal", "ideia": ideia,
                  "tipo_peca": tipo, "gatilhos": gat, "camera": {"durante": "parada"}, "assets": [], "desfocar_camera": False})
    print(f"{mid} {tipo:6} {ini:7.3f}–{fim:7.3f}  {ideia}")

plano = {"gancho_fim": None, "tipo": "orgânico", "fechamento_inicio": None, "segurar_fim": 0, "itens": itens}
os.makedirs(os.path.join(pasta, "_CLAUDE", "mapa"), exist_ok=True)
json.dump(plano, open(os.path.join(pasta, "_CLAUDE", "mapa", "plano.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# CSS comum vai em todas as cenas (cada composição é isolada)
for it in itens[1:]:
    p = os.path.join(pasta, "_CLAUDE", "motion", "hf", "src", f"{it['id']}.html")
    t = open(p, encoding="utf-8").read().replace("<style>\n\n", "<style>\n" + CSS + "\n", 1)
    open(p, "w", encoding="utf-8").write(t)
print("total", TOTAL)
