"""Rascunho de som do perfil organico (estilo-som.md) a partir do estado: headline, tela preta, cards, palavras-chave e punches.

Uso: python som_organico.py <pasta do vídeo>   → _CLAUDE/som/rascunho.json (depois: som_gravar.py)
Lê:  motions.itens (headline / branca), _CLAUDE/motion/eventos.json (cards), _CLAUDE/legendas/legendas.json (blocos com "chave"),
     _CLAUDE/camera/movimentos.json (punches), camera.flashes.
Regras (organico, 19/11/2026): template do minimalista aprovado por Johann (abertura riser_04, tela, cards, volta com flash)
+ alerta curto na headline, pop/clique em cada palavra-chave dourada (arquivo trocando, sem repetir em 20 s),
whoosh curto + batida leve em cada punch; swish na saída da headline do gancho; alerta + pop na volta da headline no CTA.
Palavra-chave a < 0,25 s de um punch: fica só o som do punch. Nada sob a tela preta além dos sons dela.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import estado

pasta = sys.argv[1]
d = estado.ler(pasta)
itens = d["motions"]["itens"]
heads = [i for i in itens if i.get("palco") == "headline"]
br = next(i for i in itens if i.get("palco") == "branca")
listas = [i for i in itens if i.get("palco") == "lista"]  # tela de lista completa (organico-minimalista1, 20/11)
fins_tela = [br["fim"]] + [l["fim"] for l in listas]
ev = json.load(open(os.path.join(pasta, "_CLAUDE", "motion", "eventos.json"), encoding="utf-8"))
leg = json.load(open(os.path.join(pasta, "_CLAUDE", "legendas", "legendas.json"), encoding="utf-8"))["blocos"]
mov = json.load(open(os.path.join(pasta, "_CLAUDE", "camera", "movimentos.json"), encoding="utf-8"))
punches = [m["tempo"] for m in mov.get("movs", []) if m["tipo"] == "punch"]

POPS = ["pop/pop_15_minimal.wav", "click/click_37_ui-pack.wav", "pop/pop_12_ui-popup.wav", "click/click_40_ui-pack.wav",
        "pop/pop_06_pop.wav", "pop/ES_User Interface, Click, Pops, Glass, UI, Pops - Epidemic Sound.wav",
        "click/click_33_confirm-tap.wav", "pop/pop_14_ui-pop.wav", "click/click_44_ui-pack2.wav",
        "pop/ES_Cartoon, Pop, Small Lid - Epidemic Sound.wav", "click/click_34_tiktok-drop.wav", "pop/pop_13_ui-popup.wav"]
WHOOSH = ["whoosh/ES_Swooshes, Whoosh, Short, Car, Fast, Dry - Epidemic Sound.wav",
          "whoosh/ES_Swooshes, Whoosh, Short, Snare - Epidemic Sound.mp3",
          "whoosh/ES_Swooshes, Whoosh, Airy, Short - Epidemic Sound.mp3"]
SWISH = ["whoosh/ES_User Interface, Motion, Swipe 08 - Epidemic Sound.wav",
         "whoosh/ES_Swooshes, Swish, Short, Bright, Fast, Flyby - Epidemic Sound.wav",
         "whoosh/whoosh_02_acute.wav", "whoosh/ES_Swooshes, Swish, Short, Tonal Flyby - Epidemic Sound.wav",
         "whoosh/whoosh_01_acute.wav", "whoosh/ES_Swooshes, Whoosh, Classic, Airy - Epidemic Sound.mp3"]
TRAVA = ["click/click_37_ui-pack.wav", "pop/pop_12_ui-popup.wav", "click/click_40_ui-pack.wav", "pop/pop_06_pop.wav",
         "click/click_44_ui-pack2.wav", "pop/pop_14_ui-pop.wav"]

THUD = ["impact/ES_Fight, Impact, Thud, Skin, Light, Small - Epidemic Sound.wav",
        "impact/ES_Rubber, Impact, Balloon, Hit, Short, Deep - Epidemic Sound.wav",
        "impact/ES_Fight, Impact, Thud, Cloth, Generic, Deep - Epidemic Sound.wav",
        "impact/ES_Rubber, Impact, Balloon, Hit, Thud 01 - Epidemic Sound.wav"]
R = []
USO = {}  # arquivo -> últimos tempos (não repetir em 20 s)


def pega(pool, t):
    """o primeiro arquivo do grupo que não tocou nos últimos 20 s (senão, o que tocou há mais tempo)."""
    livre = [a for a in pool if all(abs(t - x) >= 20 for x in USO.get(a, []))]
    a = livre[0] if livre else min(pool, key=lambda a: max(USO.get(a, [-99])))
    return a


def add(t, arq, camada, evento, alinhar="inicio", ganho=0, mx=None):
    x = {"tempo": round(t, 3), "arquivo": arq, "alinhar": alinhar, "antecipa": 0, "camada": camada, "ganho": ganho, "evento": evento}
    if mx:
        x["max"] = mx
    R.append(x)
    USO.setdefault(arq, []).append(t)


# abertura + headline do gancho
add(0.0, "riser/riser_04_inicio-metalico.mp3", "principal", "abertura: riser metálico de Johann", ganho=5)
add(0.03, "extras/extras_83_notification-alert.wav", "apoio", "headline entra com sirene: alerta curto", ganho=-2)
for h in heads:
    if h["inicio"] > 0.5 and any(abs(h["inicio"] - f) < 0.1 for f in fins_tela):  # volta junto com a saída da tela preta: só um pop depois do flash
        add(h["inicio"] + 0.2, "pop/pop_15_minimal.wav", "doce", f"{h['id']} headline volta (junto da saída da tela preta): pop")
    elif h["inicio"] > 0.5:  # volta no CTA
        add(h["inicio"], "extras/ES_User Interface, Alert, Notification, Message, Text - Epidemic Sound.wav", "principal",
            f"{h['id']} headline volta no CTA: alerta")
        add(h["inicio"] + 0.03, "pop/pop_15_minimal.wav", "doce", f"{h['id']} headline volta: pop")
    elif h["headline"].get("saida", "sobe") == "sobe" and abs(h["fim"] - br["inicio"]) > 0.05:
        add(h["fim"] - 3 / 30, "whoosh/ES_Swooshes, Whoosh, Designed, Swoosh, Light - Epidemic Sound.wav", "apoio",
            f"{h['id']} headline sobe e some: swish", alinhar="pico", ganho=-3)

# tela preta (template da tela branca do minimalista)
t0, t1 = br["inicio"], br["fim"]
add(t0, "riser/riser_02_riser.wav", "apoio", "tela preta: riser que corta seco na entrada", alinhar="pico", mx=1.7)
add(t0, "whoosh/ES_Designed, Whoosh, Medium Transition - Epidemic Sound.wav", "principal", "tela preta: whoosh", alinhar="pico")
add(t0 + 0.02, "impact/impact_21_tapa.wav", "apoio", "tela preta: estalo seco")
add(t0 + 0.02, "impact/ES_Designed, Boom, Impact, Dark, Cinematic, Downer - Epidemic Sound.wav", "grave", "tela preta: grave")
cards = [e for e in ev if e["item"] == br["id"] and e["tipo"] == "card_sobe_e_trava"]
for k, e in enumerate(cards):
    add(e["tempo"], pega(SWISH, e["tempo"]), "apoio", f"{e['id']} card: swish da subida")
    add(e["tempo"] + 0.05, pega(TRAVA + POPS, e["tempo"] + 0.05), "principal", f"{e['id']} card: clique na trava")
add(t1, "riser/ES_Designed, Riser, Metal Hit, Reverse, Build, Crescendo - Epidemic Sound.wav", "doce", "volta: riser metálico reverso até o flash", alinhar="pico")
add(t1, "whoosh/ES_Swooshes, Whoosh, Classic, Pitch, Medium 02 - Epidemic Sound.mp3", "principal", "volta: whoosh", alinhar="pico")
add(t1, "extras/extras_05_camera-flash.wav", "apoio", "volta: flash de câmera")
add(t1, "impact/ES_Designed, Impact, Glitch Impact, Thud 02 - Epidemic Sound.wav", "grave", "volta: batida glitch")

# telas de lista: entrada com whoosh grave + papel folheando; volta com flash (arquivos diferentes da tela preta)
for l in listas:
    add(l["inicio"], "whoosh/ES_Swooshes, Whoosh, Deep, Low, Cinematic - Epidemic Sound.wav", "principal", f"{l['id']} lista: whoosh", alinhar="pico")
    add(l["inicio"] + 0.02, "impact/ES_Designed, Boom, Cinematic Hit, Low Boom - Epidemic Sound.wav", "grave", f"{l['id']} lista: grave")
    add(l["inicio"] + 0.08, "extras/ES_Paper, Handle, Notepad, Several Pages, Flick Through, Flip Over - Epidemic Sound.wav", "apoio",
        f"{l['id']} lista: linhas entrando (papel)", ganho=-3)
    add(l["fim"], "whoosh/ES_Swooshes, Whoosh, Medium, Rustle By - Epidemic Sound.mp3", "principal", f"{l['id']} volta: whoosh", alinhar="pico")
    add(l["fim"], "extras/extras_06_camera.wav", "apoio", f"{l['id']} volta: flash de câmera")

# punches
for k, t in enumerate(punches):
    add(t, pega(WHOOSH, t), "principal", f"punch de câmera em {t}s: whoosh curto", alinhar="pico", ganho=-2)
    add(t, pega(THUD, t), "grave", f"punch em {t}s: batida leve", ganho=-3)

# palavras-chave douradas (longe dos outros eventos: punch, headline, tela preta)
ocupado = punches + [h["inicio"] for h in heads] + [br["inicio"], br["fim"]] + [t for l in listas for t in (l["inicio"], l["fim"])]
k = 0
for b in leg:
    if b.get("chave") is None:
        continue
    t = b["palavras"][b["chave"]]["ini"]
    if any(abs(t - p) < 0.25 for p in ocupado) or t < 0.4:
        continue
    add(t, pega(POPS, t), "principal", f"{b['id']} palavra-chave '{b['palavras'][b['chave']]['t']}': pop", ganho=-4)
    k += 1

R.sort(key=lambda x: x["tempo"])
for n, x in enumerate(R):
    x["id"] = f"sfx{n + 1:02d}"
os.makedirs(os.path.join(pasta, "_CLAUDE", "som"), exist_ok=True)
json.dump(R, open(os.path.join(pasta, "_CLAUDE", "som", "rascunho.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(R)} sons · {len(cards)} cards · {len(punches)} punches · {k} palavras-chave")
