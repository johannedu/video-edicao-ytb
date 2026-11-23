"""Rascunho de som do perfil padrao a partir dos eventos do motion e da câmera (estilo-som.md do padrao).

Uso: python som_padrao.py <pasta do vídeo>   → _CLAUDE/som/rascunho.json (depois: som_gravar.py)
Lê:  _CLAUDE/motion/eventos.json, _CLAUDE/camera/eventos_camera.json, motions.itens (telas cheias), sfx_catalogo.json.
Regras (lote isca-playbook, 23/11/2026, aprovado por Johann com 1 ajuste):
- abertura riser_04 em 0; cada evento do motion ganha o som do seu tipo (REGRAS: tipo primeiro, descrição só desempata):
  whoosh nas trocas de tela (pico no corte nas saídas: tempo + duração), pop/clique em peças de interface, impacto nas
  palavras que batem (+ grave sob os fortes), ✓ em checks, e sons temáticos (cédula, relógio, notificação, papel, lápis,
  cadeado, carimbo, brilho, erro);
- folga: evento a < 0,3 s do anterior (0,6 s se leve) não ganha som, salvo impacto/whoosh grande/carimbo;
- volta de tela cheia (palco 3) para o especialista: whoosh de chegada 0,17 s depois do corte; corte seco ganha também
  o whoosh da transição (pedido 23/11);
- câmera (chega/acelera/punch) só quando nenhum som do motion marca o momento;
- sem repetir arquivo em 20 s (grupo reserva quando o grupo acaba); dois principais a < 0,16 s: o segundo vira apoio.
Resultado no lote: 45–77 sons por vídeo (~1,0–1,3/s), sem avisos no som_gravar.py.
"""
import sys, os, json, re
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import estado
pasta = sys.argv[1]
d = estado.ler(pasta)
ev = json.load(open(f"{pasta}/_CLAUDE/motion/eventos.json", encoding="utf-8"))
evc = json.load(open(f"{pasta}/_CLAUDE/camera/eventos_camera.json", encoding="utf-8"))
CAT = sorted(s["arquivo"] for s in json.load(open(R + "/_ferramentas/sfx_catalogo.json", encoding="utf-8"))["sons"])


def F(*nomes):  # resolve nomes curtos para arquivos do catálogo
    out = []
    for n in nomes:
        m = [a for a in CAT if n in a]
        assert m, n
        out.append(m[0])
    return out


P = {
    "wh_grande": F("Medium Transition", "Classic, Pitch, Medium 02", "Tech, Data Transition 02", "Designed, Swoosh, Light", "Whoosh, Classic, Normal"),
    "wh_curto": F("Swish, Short, Bright", "Swish, Short, Tonal", "Whoosh, Short, Car", "Whoosh, Short, Snare", "whoosh_01_acute", "whoosh_02_acute", "Motion, Swipe 08"),
    "wh_fino": F("Short Swish, Thin", "Motion, Swipe 08", "Whoosh, Airy, Short", "whoosh_02_acute"),
    "wh_airy": F("Soft Airy", "Whoosh, Classic, Airy", "Medium, Rustle By"),
    "impacto": F("Thud, Cloth, Generic, Deep", "Thud, Skin, Light", "Balloon, Hit, Short, Deep", "Balloon, Hit, Thud 01", "Glitch Impact, Thud 02", "impact_21_tapa"),
    "grave": F("Cinematic Hit, Low Boom", "impact_10_bass", "impact_13_bass", "impact_07_bass", "Boom, Impact, Dark"),
    "check": F("extras_57_success", "extras_49_ding", "extras_52_success", "extras_53_success", "Confirm, Menu", "click_33_confirm"),
    "digita": F("Keyboard, Small", "click_35_ui-typing"),
    "dinheiro": F("Cash Register", "extras_01_cash", "Coin, Money, Drop Coins", "extras_02_money", "Coin, Money, Drop -", "extras_03_money"),
    "relogio": F("Ticking Clock", "extras_13_clock", "extras_17_counter", "extras_14_clock", "extras_18_counter"),
    "notifica": F("extras_85_iphone-msg", "Notification, Message, Text", "extras_77_notificacao", "extras_80_notificacao", "Notification Tone 02", "extras_86_iphone-sent"),
    "papel": F("Book, Flip Page", "Flick Through", "Flip Over, Together 01", "Flip Over, Together 02"),
    "lapis": F("extras_91_lapis"),
    "cadeado": F("Padlocks, Simple, Double", "Gate Bolt"),
    "carimbo": F("Rubber Stamp, Document -", "Rubber Stamp, Document 01"),
    "brilho": F("Shimmer, Shing", "Chime, Twinkle", "extras_93_magic-shield"),
    "erro": F("Error, Wrong, Negative", "extras_65_error"),
    "click": F("click_37_ui-pack", "Glassy, Touch", "click_40_ui-pack", "Simple, Select", "click_44_ui-pack2", "click_42_ui-pack", "Select, Previous", "click_25_button"),
    "pop": F("Pop, Small Lid", "pop_12_ui-popup", "Pop, Mouth, Finger", "pop_15_minimal", "Bubbly, Select", "pop_14_ui-pop", "Pop, Pull Out", "pop_06_pop", "Bubbly, Option", "pop_13_ui-popup", "Menu UI, Notification 02", "pop_02_pop"),
    "plim": F("extras_35_plim", "extras_40_plim", "extras_43_plim", "extras_44_plim", "extras_47_plim", "extras_34_plim"),
}
REGRAS = [  # (regex em tipo+descrição, grupo, alinhar, ganho, max)
    (r"speed.?ramp|acelera para cima|feeds disparam", "wh_grande", "pico", 0, 1.6),
    (r"painel.*(sobe|sai)|conte[uú]do.*sobe|sobe e (sai|some)|form.*sai|card_sai|botao_sai|formulario_sai|painel_troca|troca_cena|troca_formulario|whoosh_lateral", "wh_curto", "pico", -3, 1.2),
    (r"encolhe|_some|some no corte|peca_sai|pecas_somem|cai rápido|texto_cai|caixa_some|bola_papel", "wh_fino", "pico", -7, 0.8),
    (r"desfoque|desfoca", "wh_airy", "pico", -2, 1.4),
    (r"painel.*(entra|monta|chega)|tela.*(entra|monta|chega)|painel_e_capa", "wh_grande", "pico", -2, 1.4),
    (r"carimb|selo_crava", "carimbo", "inicio", -2, 1.0),
    (r"erro|tremida|vacuo|calculadora_treme|x_|✗|risc", "erro", "inicio", -5, 0.8),
    (r"bate|crava girando|numero_crava|contador_trava|numero_trava|resultado|titulo_crava|palavra_crava|kicker_crava|trava com punch|livro_cai|capa_cai", "impacto", "inicio", 0, 1.0),
    (r"check_|check_marca|marca a caixa|✓|envia|enviado|enviar|confirma", "check", "inicio", -3, 1.0),
    (r"digit|campos|teclado", "digita", "inicio", -5, 1.2),
    (r"c[eé]dula|dinheiro|r\$|cash|maquininha|moeda|verba|gasto", "dinheiro", "inicio", -3, 1.2),
    (r"contador|tick|\btique|rel[oó]gio|cron[oô]metro|ponteiro|dias_correm|meses_vira|calend", "relogio", "inicio", -6, 1.2),
    (r"notifica|mensage|whatsapp|badge|digitando|conversa", "notifica", "inicio", -4, 1.0),
    (r"papel|p[aá]gina|folha|livro|leque|folheia|capa_abre", "papel", "inicio", -4, 1.0),
    (r"caneta|assina|lapis|marca.?texto|desenha", "lapis", "inicio", -6, 1.0),
    (r"cadeado|tranc", "cadeado", "inicio", -4, 0.8),
    (r"brilh|shimmer|fa[ií]sca|luz passa|confete|raios", "brilho", "inicio", -6, 1.2),
    (r"clique|dedo|toque|toca|cursor|bot[aã]o", "click", "inicio", -3, 0.6),
    (r"acende|pulsa|pisca", "plim", "inicio", -9, 0.8),
    (r".", "pop", "inicio", -3, 0.6),
]
USO = {}


RESERVA = {"lapis": ["wh_fino", "click"], "carimbo": ["impacto"], "erro": ["impacto", "pop"], "cadeado": ["click"],
           "digita": ["click"], "brilho": ["plim"], "check": ["plim"], "papel": ["wh_fino", "pop"], "relogio": ["click"],
           "notifica": ["pop"], "dinheiro": ["plim"], "plim": ["pop"], "grave": ["impacto"]}
P["plim"] = F(*[f"extras_{k}_plim" for k in range(34, 49)])


def pega(g, t):
    for gg in [g] + RESERVA.get(g, []) + ["pop", "click"]:
        livres = [a for a in P[gg] if all(abs(t - x) >= 20 for x in USO.get(a, []))]
        if livres:
            a = livres[0]
            break
    else:
        a = min(P[g], key=lambda a: max(USO.get(a, [-99])))
    USO.setdefault(a, []).append(t)
    return a


sons = [{"tempo": 0.0, "arquivo": "riser/riser_04_inicio-metalico.mp3", "alinhar": "inicio", "camada": "principal", "ganho": 0,
         "evento": "abertura (riser de início)", "antecipa": 0}]
ultimo = -9
for e in sorted(ev, key=lambda e: e["tempo"]):
    txt = (e["tipo"] + " " + e.get("descricao", "")).lower()
    for alvo in (e["tipo"].lower(), txt):  # primeiro pelo tipo; a descrição só desempata
        for rx, g, al, gn, mx in REGRAS:
            if re.search(rx, alvo):
                break
        if g != "pop":
            break
    tpk = e["tempo"] + (e.get("duracao") or 0) if g.startswith("wh_") and re.search(r"speed|sobe|sai|some|encolhe|cai", e["tipo"].lower()) else e["tempo"]
    forte = e.get("forca") == "forte"
    leve = e.get("forca") == "leve"
    folga = 0.6 if leve else 0.3
    if g not in ("impacto", "wh_grande", "carimbo") and e["tempo"] - ultimo < folga:
        continue
    if e["tempo"] < 0.25 and g != "impacto":
        continue  # não briga com o riser no começo
    sons.append({"tempo": round(tpk, 3), "arquivo": pega(g, tpk), "alinhar": al, "camada": "principal",
                 "ganho": gn - (3 if leve else 0), "max": mx, "evento": f"{e['item']} {e['tipo']}: {e.get('descricao', '')[:70]}"})
    if forte and g in ("impacto", "carimbo"):
        sons.append({"tempo": round(e["tempo"], 3), "arquivo": pega("grave", e["tempo"]), "alinhar": "pico" if g == "wh_grande" else "inicio",
                     "camada": "grave", "ganho": -2, "max": 1.4, "evento": f"{e['item']} grave sob {e['tipo']}"})
    ultimo = e["tempo"]
# volta da tela branca (palco 3) para o especialista: whoosh de chegada logo depois do corte (pedido 23/11);
# corte seco (sem speed ramp) ganha também o whoosh da transição com pico no corte
itens = d["motions"]["itens"]
for k, x in enumerate(itens):
    nx = itens[k + 1] if k + 1 < len(itens) else None
    if str(x["palco"]) != "3" or (nx and str(nx["palco"]) == "3"):
        continue
    t = x["fim"]
    if not any(s["arquivo"].startswith("whoosh/") and abs(s["tempo"] - t) < 0.2 for s in sons):
        sons.append({"tempo": t, "arquivo": pega("wh_grande", t), "alinhar": "pico", "camada": "principal", "ganho": 0, "max": 1.4,
                     "evento": f"{x['id']} sai (corte seco) para o especialista"})
    sons.append({"tempo": round(t + 0.17, 3), "arquivo": pega("wh_curto", t + 0.17), "alinhar": "pico", "camada": "principal", "ganho": 0, "max": 1.0,
                 "evento": f"{x['id']} volta para o especialista (chegada)"})
# câmera: só quando nenhum som do motion já marca o momento
for c in evc:
    t = c["tempo"]
    if any(abs(s["tempo"] - t) < 0.25 and s["camada"] == "principal" for s in sons):
        continue
    if c["tipo"] == "punch":
        sons.append({"tempo": t, "arquivo": pega("impacto", t), "alinhar": "inicio", "camada": "principal", "ganho": -4, "max": 0.8, "evento": f"{c['id']} punch"})
    elif c["tipo"] in ("chega", "acelera"):
        sons.append({"tempo": t, "arquivo": pega("wh_curto", t), "alinhar": "pico", "camada": "principal", "ganho": -4, "max": 1.0, "evento": f"{c['id']} câmera {c['tipo']}"})
sons.sort(key=lambda s: (s["tempo"], s["camada"] != "principal"))
ult_p = -9
for s in sons:  # um protagonista por momento: o segundo principal colado vira apoio
    if s["camada"] != "principal":
        continue
    if s["tempo"] - ult_p < 0.16:
        s["camada"] = "apoio"
    else:
        ult_p = s["tempo"]
sons = [{"id": f"sfx{i + 1:02d}", **s} for i, s in enumerate(sons)]
os.makedirs(f"{pasta}/_CLAUDE/som", exist_ok=True)
json.dump(sons, open(f"{pasta}/_CLAUDE/som/rascunho.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(os.path.basename(os.path.normpath(pasta)), len(sons), "sons", dict(Counter(s["arquivo"].split("/")[0] for s in sons)))
