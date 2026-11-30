"""Rascunho de som do caixinha Laquila (30/11/2026) a partir do plano de motion (caixinha_laquila.py).

Uso: python som_caixinha.py <pasta do vídeo> [variacao]  → _CLAUDE/som/rascunho.json (depois: som_gravar.py)
- abertura: riser_04 em 0 e pop de notificação quando a caixinha aparece; whoosh leve quando ela sai;
- cada peça: swish curto na entrada e pop/clique em cada gatilho (arquivos girando, sem repetir em 20 s);
- resultado de lista (ex.: "assédio moral"): batida leve + plim.
Música: gravar com estado.py --set musica (perfil: −12 dB, ducking).
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import estado

pasta = sys.argv[1]
k = int(sys.argv[2]) if len(sys.argv) > 2 else 0
d = estado.ler(pasta)
itens = d["motions"]["itens"]
SW = ["whoosh/ES_Swooshes, Swish, Short, Bright, Fast, Flyby - Epidemic Sound.wav",
      "whoosh/ES_User Interface, Motion, Swipe 08 - Epidemic Sound.wav",
      "whoosh/whoosh_02_acute.wav",
      "whoosh/ES_Swooshes, Swish, Short, Tonal Flyby - Epidemic Sound.wav",
      "whoosh/ES_Swooshes, Whoosh, Designed, Swoosh, Light - Epidemic Sound.wav"]
CL = ["pop/pop_14_ui-pop.wav", "click/click_37_ui-pack.wav", "pop/pop_06_pop.wav", "click/click_40_ui-pack.wav",
      "pop/pop_13_ui-popup.wav", "click/click_33_confirm-tap.wav", "pop/pop_15_minimal.wav", "pop/pop_04_pop.wav",
      "pop/ES_User Interface, Click, UI Buttons, Bubbly, Select - Epidemic Sound.wav"]
r = []


def add(t, arq, al, camada, evento, g=0, mx=1.2):
    r.append({"tempo": round(t, 4), "arquivo": arq, "alinhar": al, "antecipa": 0 if al == "pico" else 1,
              "camada": camada, "ganho": g, "max": mx, "evento": evento})


ultimo = {}


def gira(lista, t, i):
    for j in range(len(lista)):
        a = lista[(i + j) % len(lista)]
        if t - ultimo.get(a, -99) >= 20:
            ultimo[a] = t
            return a
    return lista[i % len(lista)]


add(0.0, "riser/riser_04_inicio-metalico.mp3", "inicio", "principal", "abertura: riser metálico", 3, 3.0)
ns, nc = k, k
for it in itens:
    if it.get("tipo_peca") == "caixa":
        add(it["inicio"] + 0.03, "pop/pop_12_ui-popup.wav", "inicio", "apoio", "caixinha aparece (notificação)", 2)
        add(it["fim"] - 0.18, gira(SW, it["fim"], ns + 4), "pico", "apoio", "caixinha sai", -6)
        ns += 1
        continue
    g = it.get("gatilhos", [])
    add(it["inicio"] + 0.12, gira(SW, it["inicio"], ns), "pico", "apoio", f"{it['id']} peça entra", -4)
    ns += 1
    res = "resultado" in it.get("ideia", "") or " = " in it.get("ideia", "")
    for i, x in enumerate(g):
        if res and i == len(g) - 1:
            add(x["tempo"], "impact/ES_Fight, Impact, Thud, Skin, Light, Small - Epidemic Sound.wav", "inicio", "grave", f"{it['id']} resultado '{x['palavra']}'", -2)
            add(x["tempo"] + 0.03, "extras/extras_34_plim.wav", "inicio", "doce", f"{it['id']} resultado brilha", 0)
            continue
        add(x["tempo"], gira(CL, x["tempo"], nc), "inicio", "principal", f"{it['id']} '{x['palavra']}' aparece", -4, 0.6)
        nc += 1

r.sort(key=lambda x: x["tempo"])
for i, x in enumerate(r):
    x["id"] = f"sfx{i + 1:02d}"
os.makedirs(os.path.join(pasta, "_CLAUDE", "som"), exist_ok=True)
json.dump(r, open(os.path.join(pasta, "_CLAUDE", "som", "rascunho.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(r)} sons")
