"""Busca logos/ícones no Iconify (SVG) e monta a folha de contato numerada para Johann escolher.

Uso:
  python assets_buscar.py <pasta do vídeo> buscar <pedido.json>
      pedido.json: [{"id":"a02","nome":"google","opcoes":["logos:google-icon","logos:google","simple-icons:google"]}, ...]
      → baixa em Assets/_opcoes/<id>_<n>.svg, grava Assets/_opcoes/opcoes.json e a folha Assets/_opcoes/folha_vNN.png
  python assets_buscar.py <pasta do vídeo> escolher a02=1 a03=2
      → copia a opção para Assets/<id>_<nome>.svg e grava assets.itens no estado (arquivo, fonte, licença)
Fontes: api.iconify.design (coleções logos e simple-icons são CC0; logos de marca seguem sendo marcas registradas:
usar sem redesenhar nem distorcer). A folha é renderizada com o Chrome/Edge sem interface (sem dependência nova).
Licença de cada coleção é lida da própria API e anotada.
"""
import sys, os, json, re, shutil, subprocess, html, tempfile
import requests
sys.path.insert(0, os.path.dirname(__file__))
import estado

UA = {"User-Agent": "Mozilla/5.0 (fluxo-edicao)"}
NAVEG = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
         r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
OFF_WHITE = "#F5F3EE"


def licenca(prefixo, cache={}):
    if prefixo not in cache:
        r = requests.get(f"https://api.iconify.design/collection?prefix={prefixo}&info=true", headers=UA, timeout=30)
        info = r.json().get("info", {}) if r.ok else {}
        cache[prefixo] = {"colecao": info.get("name", prefixo), "licenca": info.get("license", {}).get("spdx", "?"),
                          "autor": info.get("author", {}).get("name", "")}
    return cache[prefixo]


def folha(pasta_op, opcoes, saida):
    cards = []
    for it in opcoes:
        cel = "".join(
            f'<div class="op"><div class="img">{open(os.path.join(pasta_op, o["arquivo"]), encoding="utf-8").read()}</div>'
            f'<div class="n">{it["id"]} · {k}</div><div class="s">{html.escape(o["fonte"])}</div></div>'
            for k, o in enumerate(it["opcoes"], 1))
        cards.append(f'<div class="linha"><div class="t">{it["id"]} {html.escape(it["nome"])}</div>{cel}</div>')
    pag = f"""<html><head><meta charset="utf-8"><style>
body{{margin:0;background:{OFF_WHITE};font-family:Arial;padding:24px}}
.linha{{display:flex;align-items:center;gap:18px;margin-bottom:22px}}
.t{{width:120px;font-weight:bold;font-size:20px}}
.op{{background:#fff;border-radius:16px;box-shadow:0 2px 10px #0001;padding:14px;width:220px;text-align:center}}
.img{{height:120px;display:flex;align-items:center;justify-content:center}}
.img svg{{max-height:110px;max-width:190px;width:auto;height:110px}}
.n{{font-weight:bold;font-size:18px;margin-top:8px}} .s{{font-size:12px;color:#666}}
</style></head><body>{''.join(cards)}</body></html>"""
    h = os.path.join(pasta_op, "_folha.html")
    open(h, "w", encoding="utf-8").write(pag)
    alt = 60 + 190 * len(opcoes)
    larg = 200 + 260 * max(len(i["opcoes"]) for i in opcoes)
    nav = next(p for p in NAVEG if os.path.exists(p))
    perfil = tempfile.mkdtemp(prefix="hf_")
    subprocess.run([nav, "--headless=new", "--disable-gpu", f"--user-data-dir={perfil}", "--hide-scrollbars",
                    f"--window-size={larg},{alt}", f"--screenshot={os.path.abspath(saida)}", "file:///" + os.path.abspath(h).replace("\\", "/")],
                   check=True, capture_output=True, timeout=120)
    shutil.rmtree(perfil, ignore_errors=True)


def buscar(pasta, pedido_arq):
    pedido = json.load(open(pedido_arq, encoding="utf-8"))
    op_dir = os.path.join(pasta, "Assets", "_opcoes")
    os.makedirs(op_dir, exist_ok=True)
    saida = []
    for it in pedido:
        ops = []
        for k, ic in enumerate(it["opcoes"], 1):
            pre, nome = ic.split(":")
            r = requests.get(f"https://api.iconify.design/{pre}/{nome}.svg", headers=UA, timeout=30)
            if not r.ok or "<svg" not in r.text:
                print(f"  {it['id']} {ic}: não encontrado")
                continue
            arq = f"{it['id']}_{len(ops) + 1}.svg"
            open(os.path.join(op_dir, arq), "w", encoding="utf-8").write(r.text)
            lic = licenca(pre)
            ops.append({"arquivo": arq, "fonte": f"iconify {ic}", **lic})
        saida.append({"id": it["id"], "nome": it["nome"], "opcoes": ops})
    json.dump(saida, open(os.path.join(op_dir, "opcoes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    vs = [int(m.group(1)) for f in os.listdir(op_dir) if (m := re.match(r"folha_v(\d+)\.png$", f))]
    png = os.path.join(op_dir, f"folha_v{max(vs + [0]) + 1:02d}.png")
    folha(op_dir, saida, png)
    print(f"folha: {png}")
    for it in saida:
        print(f"  {it['id']} {it['nome']}: " + " | ".join(f"{k} {o['fonte']} ({o['licenca']})" for k, o in enumerate(it["opcoes"], 1)))


def escolher(pasta, escolhas):
    op_dir = os.path.join(pasta, "Assets", "_opcoes")
    opcoes = {i["id"]: i for i in json.load(open(os.path.join(op_dir, "opcoes.json"), encoding="utf-8"))}
    d = estado.ler(pasta)
    itens = {i["id"]: i for i in d.get("assets", {}).get("itens", [])}
    for e in escolhas:
        aid, n = e.split("=")
        o = opcoes[aid]["opcoes"][int(n) - 1]
        destino = os.path.join(pasta, "Assets", f"{aid}_{opcoes[aid]['nome']}.svg")
        if os.path.exists(destino):
            raise SystemExit(f"ERRO: {destino} já existe; nada foi sobrescrito.")
        shutil.copy2(os.path.join(op_dir, o["arquivo"]), destino)
        itens.setdefault(aid, {"id": aid})
        itens[aid].update({"arquivo": os.path.relpath(destino, pasta).replace("\\", "/"), "fonte": o["fonte"],
                           "licenca": o["licenca"], "status": "ok"})
        print(f"{aid} → {destino} ({o['fonte']}, {o['licenca']})")
    d.setdefault("assets", {})["itens"] = sorted(itens.values(), key=lambda i: i["id"])
    estado.gravar(pasta, d)


if __name__ == "__main__":
    pasta, cmd = sys.argv[1], sys.argv[2]
    buscar(pasta, sys.argv[3]) if cmd == "buscar" else escolher(pasta, sys.argv[3:])
