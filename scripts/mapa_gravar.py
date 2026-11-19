"""Grava o plano das animações no estado, preservando o status dos itens já aprovados.

Uso: python mapa_gravar.py <pasta do vídeo> [--aprovar mo01,mo02 | --aprovar todos]
Lê _CLAUDE/mapa/plano.json  {gancho_fim, tipo, fechamento_inicio, itens[{id,inicio,fim,palco,legenda,ideia,gatilhos,...}],
                              batidas_camera[], assets[]}
Grava: motions.plano (gancho, tipo, fechamento), motions.itens (cada item com status proposto/aprovado),
       camera.intencoes (por item + batidas), assets.itens.
Avisos: item que começa/termina a menos de 0,35 s de um corte sem cair nele (vaza frames no segmento vizinho);
        itens sobrepostos; palco repetido 3 vezes seguidas; gatilho fora do item.
"""
import sys, os, json, argparse
sys.path.insert(0, os.path.dirname(__file__))
from tempo import s2f, f2s, tc
import estado

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--aprovar", default="")
a = ap.parse_args()
d = estado.ler(a.pasta)
plano = json.load(open(os.path.join(a.pasta, "_CLAUDE", "mapa", "plano.json"), encoding="utf-8"))

cortes, off = [], 0
for s in d["cortes"]["segmentos"]:
    off += s2f(s["fim"]) - s2f(s["inicio"])
    cortes.append(f2s(off))
cortes = cortes[:-1]

velhos = {it["id"]: it for it in d.get("motions", {}).get("itens", [])}
aprovar = set(x.strip() for x in a.aprovar.split(",") if x.strip())
avisos, itens = [], []
for it in plano["itens"]:
    v = velhos.get(it["id"], {})
    st = v.get("status", "proposto")
    if "todos" in aprovar or it["id"] in aprovar:
        st = "aprovado"
    novo = dict(it, status=st)
    for k in ("render", "eventos", "versao"):
        if k in v:
            novo[k] = v[k]
    itens.append(novo)
    for borda in ("inicio", "fim"):
        t = it[borda]
        perto = [c for c in cortes if 0.001 < abs(c - t) < 0.35]
        if perto:
            avisos.append(f"{it['id']} {borda} {tc(t)} perto do corte {perto[0]:.3f}s: usar o tempo exato do corte?")
    for g in it.get("gatilhos", []):
        if not (it["inicio"] - 0.05 <= g["tempo"] <= it["fim"] + 0.05):
            avisos.append(f"{it['id']} gatilho '{g['palavra']}' {tc(g['tempo'])} fora do item")
for x, y in zip(itens, itens[1:]):
    if y["inicio"] < x["fim"] - 0.001:
        avisos.append(f"{x['id']} e {y['id']} se sobrepõem")
for x, y, z in zip(itens, itens[1:], itens[2:]):
    if x["palco"] == y["palco"] == z["palco"]:
        avisos.append(f"palco {x['palco']} 3 vezes seguidas: {x['id']}–{z['id']}")

d.setdefault("motions", {})
d["motions"]["plano"] = {**d["motions"].get("plano", {}), "gancho_fim": plano.get("gancho_fim"), "tipo": plano.get("tipo"),
                         "fechamento_inicio": plano.get("fechamento_inicio"), "versao_cortes": d["cortes"]["versao"]}
d["motions"]["itens"] = itens
d.setdefault("camera", {})["intencoes"] = {"itens": {it["id"]: it.get("camera", {}) for it in itens},
                                           "batidas": plano.get("batidas_camera", [])}
velhos_a = {x["id"]: x for x in d.get("assets", {}).get("itens", [])}
d.setdefault("assets", {})["itens"] = [{**x, **velhos_a.get(x["id"], {})} for x in plano.get("assets", [])]
estado.gravar(a.pasta, d)
cob = sum(it["fim"] - it["inicio"] for it in itens)
print(f"{len(itens)} itens gravados · cobrem {cob:.1f}s de {f2s(off):.1f}s · aprovados {sum(i['status']=='aprovado' for i in itens)}")
print("Avisos: " + ("\n  " + "\n  ".join(avisos) if avisos else "nenhum"))
