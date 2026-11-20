"""Rascunho de som do perfil minimalista (estilo-som.md) a partir do estado: abertura, flash do gancho, tela branca, cards,
volta com flash negativo e troca para o plano fechado do fechamento.

Uso: python som_minimalista.py <pasta do vídeo> [variacao]   → _CLAUDE/som/rascunho.json (depois: som_gravar.py)
     variacao (0, 1, 2…): gira o primeiro arquivo de swish/clique dos cards, para vídeos do mesmo lote não soarem iguais.
Lê:  _CLAUDE/motion/eventos.json (corte_para_tela_branca, card_sobe_e_trava, volta_ao_video_flash_negativo),
     camera.flashes e camera.parametros.planos.
Regras (modelo aprovado por Johann no minimalista-3874, 19/11; lote 20/11 aprovado com este script):
- abertura: riser_04 em 0 (+5 dB) e pop leve na primeira palavra;
- flash que leva ao plano aberto (fim do gancho): whoosh com pico no flash, batida leve, estalo de flash;
- flash que leva ao plano fechado (fechamento/CTA): whoosh + batida leve + estalo de flash;
- entrada da tela branca: riser que corta seco, whoosh, tapa e grave;
- cada card: swish com pico 0,05 s depois do evento e clique/pop na trava (0,10 s), arquivo trocando a cada card;
- volta com flash negativo: riser metálico reverso, whoosh, flash de câmera e batida glitch (o flash da volta não ganha outro som).
A música não entra aqui: grave com estado.py --set musica.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import estado

pasta = sys.argv[1]
k = int(sys.argv[2]) if len(sys.argv) > 2 else 0
d = estado.ler(pasta)
ev = json.load(open(os.path.join(pasta, "_CLAUDE", "motion", "eventos.json"), encoding="utf-8"))
flashes = d["camera"]["flashes"]
planos = d["camera"]["parametros"]["planos"]

SW = ["whoosh/ES_User Interface, Motion, Swipe 08 - Epidemic Sound.wav",
      "whoosh/ES_Swooshes, Swish, Short, Bright, Fast, Flyby - Epidemic Sound.wav",
      "whoosh/whoosh_02_acute.wav",
      "whoosh/ES_Swooshes, Swish, Short, Tonal Flyby - Epidemic Sound.wav",
      "whoosh/ES_Swooshes, Whoosh, Designed, Swoosh, Light - Epidemic Sound.wav",
      "whoosh/ES_Designed, Whoosh, Soft Airy - Epidemic Sound.wav"]
CL = ["click/click_37_ui-pack.wav", "pop/pop_12_ui-popup.wav", "click/click_40_ui-pack.wav",
      "pop/pop_06_pop.wav", "click/click_33_confirm-tap.wav", "pop/pop_14_ui-pop.wav"]

r = []
def add(t, arq, al, camada, evento, g=0):
    r.append({"tempo": round(t, 4), "arquivo": arq, "alinhar": al, "antecipa": 0, "camada": camada, "ganho": g, "evento": evento})

add(0.0, "riser/riser_04_inicio-metalico.mp3", "inicio", "principal", "abertura: riser metálico, mais alto", 5)
add(0.06, "pop/pop_15_minimal.wav", "inicio", "doce", "abertura: primeira legenda")

volta = next(e for e in ev if e["tipo"] == "volta_ao_video_flash_negativo")["tempo"]
branca = next(e for e in ev if e["tipo"] == "corte_para_tela_branca")["tempo"]

def plano_depois(t):
    for x in planos:
        if x["de"] >= t - 0.01:
            return x["plano"]

for f0, f1 in flashes:
    if abs(f1 - volta) < 0.1 or abs(f0 - volta) < 0.1:
        continue
    if plano_depois(f0) == "aberto":
        add(f0, "whoosh/ES_Swooshes, Whoosh, Short, Car, Fast, Dry - Epidemic Sound.wav", "pico", "principal", "flash fim do gancho: whoosh")
        add(f0, "impact/ES_Fight, Impact, Thud, Skin, Light, Small - Epidemic Sound.wav", "inicio", "grave", "flash fim do gancho: batida")
        add(f0, "extras/extras_09_camera.wav", "inicio", "apoio", "flash fim do gancho: estalo de flash")
    else:
        add(f0, "whoosh/ES_Swooshes, Whoosh, Medium, Rustle By - Epidemic Sound.mp3", "pico", "principal", "fechamento: troca para plano fechado, whoosh")
        add(f0, "impact/ES_Rubber, Impact, Balloon, Hit, Short, Deep - Epidemic Sound.wav", "inicio", "grave", "fechamento: batida leve")
        add(f0, "extras/extras_09_camera.wav", "inicio", "apoio", "fechamento: estalo do flash")

add(branca, "riser/riser_02_riser.wav", "pico", "apoio", "tela branca: riser que corta seco na entrada")
add(branca, "whoosh/ES_Designed, Whoosh, Medium Transition - Epidemic Sound.wav", "pico", "principal", "tela branca: whoosh")
add(branca + 0.02, "impact/impact_21_tapa.wav", "inicio", "apoio", "tela branca: estalo seco")
add(branca + 0.02, "impact/ES_Designed, Boom, Impact, Dark, Cinematic, Downer - Epidemic Sound.wav", "pico", "grave", "tela branca: grave", -2)

for n, e in enumerate([e for e in ev if e["tipo"] == "card_sobe_e_trava"]):
    nome = e["descricao"].split("card escuro ")[-1].split(" sobe")[0]
    add(e["tempo"] + 0.05, SW[(n + k) % len(SW)], "pico", "apoio", f"{e['id']} card {nome}: swish da subida")
    add(e["tempo"] + 0.10, CL[(n + k) % len(CL)], "inicio", "principal", f"{e['id']} card {nome}: clique na trava")

add(volta, "riser/ES_Designed, Riser, Metal Hit, Reverse, Build, Crescendo - Epidemic Sound.wav", "pico", "doce", "volta: riser metálico reverso até o flash")
add(volta, "whoosh/ES_Swooshes, Whoosh, Classic, Pitch, Medium 02 - Epidemic Sound.mp3", "pico", "principal", "volta: whoosh")
add(volta, "extras/extras_05_camera-flash.wav", "pico", "apoio", "volta: flash de câmera")
add(volta, "impact/ES_Designed, Impact, Glitch Impact, Thud 02 - Epidemic Sound.wav", "pico", "grave", "volta: batida glitch")

r.sort(key=lambda x: x["tempo"])
r = [{"id": f"sfx{i + 1:02d}", **x} for i, x in enumerate(r)]
sd = os.path.join(pasta, "_CLAUDE", "som")
os.makedirs(sd, exist_ok=True)
json.dump(r, open(os.path.join(sd, "rascunho.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{os.path.basename(os.path.normpath(pasta))}: {len(r)} sons → {os.path.join(sd, 'rascunho.json')}")
