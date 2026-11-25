"""Monta o vídeo a partir do estado (sem programa de edição). Cada etapa acrescenta uma camada.

Uso: python montar.py <pasta do vídeo> <etapa> [--final] [--sem_marcadores]
  <etapa>  nome que vai no arquivo (cortes, motion-legendas, camera, som, final)
  --final  1080×1920, qualidade alta, sem contador nem marcadores (só na edit-som)
Saída: Renders/<projeto>_<etapa>_vNN.mp4 (nunca sobrescreve) e _CLAUDE/renders/<mesmo nome>.json com o mapa
       sequência ↔ origem (o tempo_revisao.py usa esse mapa).
Camadas: cortes (segmentos do arquivo normalizado) + tela dividida (palco 2: câmera na metade de baixo,
  recorte a partir de camera.dividida_y) + desfoque nas ênfases + motion (MOV com alfa, motions.render.arquivo)
  + flash de negativo (camera.flashes) + marcadores + contador M:SS,d. O fim segura o último quadro por motions.plano.segurar_fim.
  Áudio: fade de 1 frame em cada ponta de segmento (tira o estalo das junções). Voz sem nenhum outro filtro.
Próximas etapas acrescentam: motion (sobreposições/telas), legendas, câmera (escala/posição por quadro), som.
"""
import sys, os, json, re, argparse, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from tempo import s2f, f2s, tc, FPS
import estado

FONTE = "C\\:/Windows/Fonts/arialbd.ttf"

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("etapa")
ap.add_argument("--final", action="store_true")
ap.add_argument("--sem_marcadores", action="store_true")
ap.add_argument("--medir", action="store_true", help="só mede a loudness da mistura (1ª passada) e grava em som.loudnorm_medido")
ap.add_argument("--sem_camadas", action="store_true", help="só o corte (sem motion, legendas etc.)")
a = ap.parse_args()

d = estado.ler(a.pasta)
proj = d["projeto"]
fonte_video = os.path.join(a.pasta, d["midia"]["normalizado"])
segs = d["cortes"]["segmentos"]

# mapa da sequência (em frames exatos)
mapa, off = [], 0
for s in segs:
    f0, f1 = s2f(s["inicio"]), s2f(s["fim"])
    mapa.append({"id": s["id"], "origem_ini": f2s(f0), "origem_fim": f2s(f1), "seq_ini": f2s(off), "seq_fim": f2s(off + f1 - f0)})
    off += f1 - f0
dur_seq = f2s(off)


def origem_para_seq(t):
    for m in mapa:
        if m["origem_ini"] <= t <= m["origem_fim"]:
            return m["seq_ini"] + t - m["origem_ini"]
    # fora do corte: no ponto de corte seguinte
    for m in mapa:
        if m["origem_ini"] > t:
            return m["seq_ini"]
    return dur_seq


# versão
rd = os.path.join(a.pasta, "Renders")
os.makedirs(rd, exist_ok=True)
base = f"{proj}_{a.etapa}_v"
vs = [int(m.group(1)) for f in os.listdir(rd) if (m := re.match(re.escape(base) + r"(\d+)\.mp4$", f))]
nome = f"{base}{max(vs + [0]) + 1:02d}"
saida = os.path.join(rd, nome + ".mp4")

fl = []
entradas = ["-i", fonte_video]
render_cam = d.get("camera", {}).get("render", {}).get("arquivo") if not a.sem_camadas else None
for i, m in enumerate(mapa):
    n = s2f(m["origem_fim"]) - s2f(m["origem_ini"])
    dur = f2s(n)
    if not render_cam:
        fl.append(f"[0:v]trim=start_frame={s2f(m['origem_ini'])}:end_frame={s2f(m['origem_fim'])},setpts=PTS-STARTPTS[v{i}]")
    fl.append(f"[0:a]atrim=start={m['origem_ini']:.5f}:end={m['origem_fim']:.5f},asetpts=PTS-STARTPTS,"
              f"afade=t=in:d={1/FPS:.4f},afade=t=out:st={dur - 1/FPS:.4f}:d={1/FPS:.4f}[a{i}]")
if render_cam:
    # câmera já enquadrada quadro a quadro na sequência (camera_calc.py); o áudio continua vindo da origem
    entradas += ["-i", os.path.join(a.pasta, render_cam)]
    fl.append("".join(f"[a{i}]" for i in range(len(mapa))) + f"concat=n={len(mapa)}:v=0:a=1[ac0]")
    fl.append("[1:v]setpts=PTS-STARTPTS[vc0]")
else:
    fl.append("".join(f"[v{i}][a{i}]" for i in range(len(mapa))) + f"concat=n={len(mapa)}:v=1:a=1[vc0][ac0]")

# ---- camadas por cima do corte (cada etapa acrescenta) ----
mot = d.get("motions", {})
render_motion = mot.get("render", {}).get("arquivo") if not a.sem_camadas else None
itens = mot.get("itens", []) if render_motion else []
segurar = float(mot.get("plano", {}).get("segurar_fim", 0) or 0) if render_motion else 0.0
total = dur_seq + segurar
fl.append(f"[vc0]tpad=stop_mode=clone:stop_duration={segurar:.3f}[vc1]")
fl.append(f"[ac0]apad=whole_dur={total:.4f}[ac]")
cur = "[vc1]"
# tela dividida: a câmera ocupa a metade de baixo (recorte 1080×960 a partir de dividida_y)
div = [(it["inicio"], it["fim"]) for it in itens if str(it.get("palco")) == "2"]
if div:
    y0 = int(d.get("camera", {}).get("dividida_y", 200))
    en = "+".join(f"between(t\\,{x:.3f}\\,{y:.3f})" for x, y in div)
    fl.append(f"{cur}split=2[cdA][cdB]")
    fl.append(f"[cdB]crop=1080:960:0:{y0}[cdC]")
    fl.append(f"[cdA][cdC]overlay=0:960:enable='{en}'[cdD]")
    cur = "[cdD]"
# ênfase: câmera desfocada só durante o item (entra e sai em 0,25 s)
des = [(it["inicio"], it["fim"]) for it in itens if it.get("desfocar_camera")]
for k, (x, y) in enumerate(des):
    fl.append(f"{cur}split=2[bA{k}][bB{k}]")
    fl.append(f"[bB{k}]gblur=sigma=26,format=yuva420p,fade=t=in:st={x:.3f}:d=0.25:alpha=1,fade=t=out:st={y - 0.25:.3f}:d=0.25:alpha=1[bC{k}]")
    fl.append(f"[bA{k}][bC{k}]overlay=0:0:enable='between(t\\,{x:.3f}\\,{y:.3f})'[bD{k}]")
    cur = f"[bD{k}]"
# chicote (perfil caixinha, 25/11): desfoque só na horizontal, 0,12 s antes até 0,10 s depois do início do item
# (a pergunta da caixinha entra com a câmera "varrendo" de lado; ref Dfive8MR83X). Só age em item com "whip": true.
whip = [it["inicio"] for it in itens if it.get("whip")]
for k, x in enumerate(whip):
    a0, a1 = max(0.0, x - 0.12), x + 0.10
    fl.append(f"{cur}split=2[wA{k}][wB{k}]")
    fl.append(f"[wB{k}]gblur=sigma=48:sigmaV=0.5[wC{k}]")
    fl.append(f"[wA{k}][wC{k}]overlay=0:0:enable='between(t\\,{a0:.3f}\\,{a1:.3f})'[wD{k}]")
    cur = f"[wD{k}]"
# animações (camada com transparência)
if render_motion:
    km = len(entradas) // 2
    entradas += ["-i", os.path.join(a.pasta, render_motion)]
    # corta a camada no quadro exato do fim (o render arredonda a duração para cima e pode ter 1 quadro a mais)
    # e põe +1 quadro transparente: com eof_action=pass o overlay às vezes larga o último quadro da camada
    # (item no fim do render mostrava 1 quadro da câmera antes do corte; 4622/4625, 23/11)
    fim_mot = s2f(max(it["fim"] for it in itens) + segurar) if itens else None
    corta = f"trim=end_frame={fim_mot}," if fim_mot else ""
    # os dois lados com o mesmo relógio (quadro N em N/30 s): senão a câmera chega uma fração antes e o
    # overlay pega o quadro anterior do motion (branco 1 quadro depois do corte no 4620, 23/11)
    fl.append(f"[{km}:v]{corta}format=yuva444p,tpad=stop=1:stop_mode=add:color=black@0,settb=1/{FPS},setpts=N[mpad]")
    fl.append(f"{cur}settb=1/{FPS},setpts=N[mbase]")
    fl.append(f"[mbase][mpad]overlay=0:0:format=auto:eof_action=pass[cm]")
    cur = "[cm]"
# legendas (camada com transparência, por cima do motion; some sozinha sob as telas cheias)
render_leg = d.get("legendas", {}).get("render", {}).get("arquivo") if not a.sem_camadas else None
if render_leg:
    k = len(entradas) // 2
    entradas += ["-i", os.path.join(a.pasta, render_leg)]
    fl.append(f"{cur}[{k}:v]overlay=0:0:format=auto:eof_action=pass[cl]")
    cur = "[cl]"
# flash de negativo (perfil minimalista): inverte o quadro inteiro nos trechos de camera.flashes ([[ini, fim], ...] em s da sequência)
fla = d.get("camera", {}).get("flashes", []) if not a.sem_camadas else []
if fla:
    en = "+".join(f"between(t\\,{x:.4f}\\,{y - 0.001:.4f})" for x, y in fla)
    fl.append(f"{cur}negate=enable='{en}'[cneg]")
    cur = "[cneg]"
fl.append(f"{cur}null[vc]")
dur_seq = total

# ---- som: voz (sem filtro) + trilha de efeitos + música com ducking, volume final −14 LUFS ----
aout = "[ac]"
sfx_r = d.get("sfx", {}).get("render", {}).get("arquivo") if not a.sem_camadas else None
mus = d.get("musica") if not a.sem_camadas else None
if sfx_r or mus:
    partes = ["[vz]"]
    fl.append("[ac]asplit=2[vz][vsc]" if mus else "[ac]anull[vz]")
    if sfx_r:
        ks = len(entradas) // 2
        entradas += ["-i", os.path.join(a.pasta, sfx_r)]
        fl.append(f"[{ks}:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={total:.4f}[sx]")
        partes.append("[sx]")
    if mus:
        kmu = len(entradas) // 2
        entradas += ["-i", mus["arquivo"]]
        fim_fade = total - mus.get("fade_out", 1.5)
        fl.append(f"[{kmu}:a]atrim=start={mus.get('inicio', 0):.3f}:duration={total:.4f},asetpts=PTS-STARTPTS,"
                  f"aformat=sample_rates=48000:channel_layouts=stereo,volume={mus.get('volume_db', -14)}dB,"
                  f"afade=t=in:d=0.4,afade=t=out:st={fim_fade:.3f}:d={mus.get('fade_out', 1.5)}[mu0]")
        fl.append("[vsc]aformat=sample_rates=48000:channel_layouts=stereo[vsc2]")
        fl.append(f"[mu0][vsc2]sidechaincompress=threshold={mus.get('limiar', 0.02)}:ratio={mus.get('razao', 6)}:attack=20:release=350[mu]")
        partes.append("[mu]")
    fl.append("".join(partes) + f"amix=inputs={len(partes)}:normalize=0:duration=first[mx]")
    # Limitador de pico depois do loudnorm (19/11): quando a mistura passa de 0 dBTP, o loudnorm não segura o teto
    # e o AAC estoura (organico-padrao5 saiu com +1,5 dB). Sobreamostrado 4× para pegar o pico real; teto −2 dBFS.
    LIMITADOR = ",aresample=192000,alimiter=limit=0.79:level=disabled:attack=1:release=50,aresample=48000"
    ln = d.get("som", {}).get("loudnorm_medido") if a.final else None
    if ln:  # 2ª passada (medida antes): exato
        fl.append(f"[mx]loudnorm=I=-14:TP=-1:LRA=11:measured_I={ln['input_i']}:measured_TP={ln['input_tp']}:"
                  f"measured_LRA={ln['input_lra']}:measured_thresh={ln['input_thresh']}:offset={ln['target_offset']}:linear=true{LIMITADOR}[ao]")
    elif a.medir:
        fl.append("[mx]loudnorm=I=-14:TP=-1:LRA=11:print_format=json[ao]")
    else:
        fl.append(f"[mx]loudnorm=I=-14:TP=-1:LRA=11{LIMITADOR}[ao]")
    aout = "[ao]"

if a.final:
    fl.append("[vc]scale=1080:1920:flags=lanczos,format=yuv420p[vo]")
    venc = ["-c:v", "libx264", "-crf", "16", "-preset", "slow"]
else:
    cont = ("drawtext=fontfile='" + FONTE + "':fontsize=22:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=6:"
            "x=w-tw-12:y=12:text='%{eif\\:floor(t/60)\\:d}\\:%{eif\\:mod(floor(t)\\,60)\\:d\\:2}\\,%{eif\\:mod(floor(t*10)\\,10)\\:d}'")
    chain = ["scale=540:960:flags=bilinear", cont]
    if not a.sem_marcadores:
        for mk in d.get("marcadores", []):
            t = origem_para_seq(mk["tempo"])
            chain.append(f"drawtext=fontfile='{FONTE}':fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6:boxborderw=5:"
                         f"x=12:y=12:text='{mk['id']}':enable='between(t\\,{max(0, t - 0.4):.2f}\\,{t + 1.6:.2f})'")
    fl.append("[vc]" + ",".join(chain) + ",format=yuv420p[vo]")
    venc = ["-c:v", "libx264", "-crf", "28", "-preset", "veryfast"]

os.makedirs(os.path.join(a.pasta, "_CLAUDE", "renders"), exist_ok=True)
script = os.path.join(a.pasta, "_CLAUDE", "renders", nome + ".filtro.txt")
open(script, "w", encoding="utf-8").write(";\n".join(fl))
cmd = ["ffmpeg", "-v", "error", "-y", *entradas, "-/filter_complex", script, "-map", "[vo]", "-map", aout,
       *venc, "-r", str(FPS), "-c:a", "aac", "-b:a", "256k" if a.final else "192k", "-movflags", "+faststart", saida]
if a.medir:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", *entradas, "-/filter_complex", script, "-map", aout, "-map", "[vo]", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    t = r.stderr
    med = json.loads(t[t.rindex("{"): t.rindex("}") + 1])
    d2 = estado.ler(a.pasta)
    d2.setdefault("som", {})["loudnorm_medido"] = med
    estado.gravar(a.pasta, d2)
    print(f"medido: I={med['input_i']} LUFS · TP={med['input_tp']} · LRA={med['input_lra']} (gravado em som.loudnorm_medido)")
    sys.exit(0)
subprocess.run(cmd, check=True)
json.dump({"render": nome, "versao_cortes": d["cortes"]["versao"], "duracao": dur_seq, "mapa": mapa,
           "marcadores": [{"id": mk["id"], "seq": round(origem_para_seq(mk["tempo"]), 2)} for mk in d.get("marcadores", [])]},
          open(os.path.join(a.pasta, "_CLAUDE", "renders", nome + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"ok: {saida} · {tc(dur_seq)} · {len(mapa)} segmentos")
