"""Monta uma combinação HOOK + BODY + CTA do lote 4x4 com música única, sons de emenda e −14 LUFS.

Uso: python combinar_4x4.py <h> <b> <c> [--versao 01] [--hook_v 02] [--musica_db -26] [--revisao]
Lê:  entrega videos/24-11 LEVA RECESSO/HOOK h_v01.mp4, BODY b_v01.mp4, CTA c_v01.mp4 (finais aprovados, sem música),
     musicas/YTSave.to_YouTube_Media_i1ovX-WiC-M_Reprise-Class-Act_007_vbr.mp3, _ferramentas/sfx_catalogo.json (pico de cada som).
Grava: videos/2026-11-24_4x4-combinacoes/Renders/H{h}-B{b}-C{c}_vNN.mp4 (1080×1920, 30 fps, −14 LUFS, TP −1).
Regras do lote: cada peça entra inteira, corte seco; áudio de cada peça cortado/estendido na duração exata do vídeo dela.
- emenda hook→body (o hook já fecha no fechado com flash de negativo; body abre no aberto): whoosh com pico no corte +
  batida grave no corte + estalo (flash de câmera) nos 2 quadros do negativo;
- emenda body→CTA (os dois no plano aberto): whoosh leve com pico no corte;
- música contínua do começo ao fim, abaixada sob a voz (sidechain), fade de saída 1,5 s;
- loudness em 2 passadas: mede a mistura, depois normaliza para −14 LUFS / −1 dBTP.
"""
import os, sys, json, subprocess, argparse

R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENT = os.path.join(R, "entrega videos", "24-11 LEVA RECESSO")
MUS = os.path.join(R, "musicas", "YTSave.to_YouTube_Media_i1ovX-WiC-M_Reprise-Class-Act_007_vbr.mp3")
ES = "Epidemic Sound"
ap = argparse.ArgumentParser()
ap.add_argument("h"); ap.add_argument("b"); ap.add_argument("c")
ap.add_argument("--versao", default="01")
ap.add_argument("--hook_v", default="01", help="versão do HOOK na entrega (02 = hook forte, 26/11)")
ap.add_argument("--musica_db", type=float, default=-26.0, help="loudness alvo da música antes do abaixamento (LUFS)")
a = ap.parse_args()

pecas = [os.path.join(ENT, f"{n} {x}_v{v}.mp4") for n, x, v in (("HOOK", a.h, a.hook_v), ("BODY", a.b, "01"), ("CTA", a.c, "01"))]


def frames(p):
    return int(json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                                          "stream=nb_read_packets", "-of", "json", p], capture_output=True, text=True).stdout)["streams"][0]["nb_read_packets"])


nf = [frames(p) for p in pecas]
dur = [n / 30 for n in nf]
cut1, cut2, total = dur[0], dur[0] + dur[1], sum(dur)

cat = {s["arquivo"]: s for s in json.load(open(os.path.join(R, "_ferramentas", "sfx_catalogo.json"), encoding="utf-8"))["sons"]}
# (arquivo, tempo do evento, alinhar pico|inicio, pico alvo dBFS)
sons = [(f"whoosh/ES_Swooshes, Whoosh, Short, Deep Reversed, Dry - {ES}.wav", cut1, "pico", -16),
        ("impact/impact_13_bass.wav", cut1, "pico", -13),
        ("extras/extras_05_camera-flash.wav", cut1 - 2 / 30, "inicio", -19),
        (f"whoosh/ES_Designed, Whoosh, Soft Airy - {ES}.wav", cut2, "pico", -21)]


def loud(arq):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", arq, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float([l for l in o.splitlines() if l.strip().startswith("I:")][-1].split()[1])


ent, fl = [], []
for p in pecas:
    ent += ["-i", p]
for i, d in enumerate(dur):
    fl.append(f"[{i}:v]setpts=PTS-STARTPTS[v{i}];[{i}:a]atrim=0:{d:.4f},apad=whole_dur={d:.4f},asetpts=PTS-STARTPTS[a{i}]")
fl.append("[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][voz]")
fl.append("[voz]asplit=2[voz1][vozsc]")
k = 3
mix = ["[voz1]"]
for arq, t, al, alvo in sons:
    s = cat[arq]
    ini = s.get("inicio_util", 0) or 0
    pk = s["pico"] if al == "pico" else 0
    st = max(0.0, t - pk)
    ganho = alvo - s["pico_db"]
    ent += ["-i", os.path.join(R, "sfx", arq)]
    fl.append(f"[{k}:a]atrim=start={ini:.4f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={ganho:.1f}dB,"
              f"adelay={int(st * 1000)}|{int(st * 1000)}[s{k}]")
    mix.append(f"[s{k}]")
    k += 1
# música: nivelada pela loudness medida, abaixada pela voz, fade no fim
mg = a.musica_db - loud(MUS)
ent += ["-i", MUS]
fl.append(f"[{k}:a]atrim=0:{total:.4f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={mg:.1f}dB,"
          f"afade=t=in:d=0.15,afade=t=out:st={total - 1.5:.3f}:d=1.5[mus]")
fl.append("[mus][vozsc]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=400[musd]")
mix.append("[musd]")
fl.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first[mx]")

od = os.path.join(R, "videos", "2026-11-24_4x4-combinacoes", "Renders")
os.makedirs(od, exist_ok=True)
nome = f"H{a.h}-B{a.b}-C{a.c}_v{a.versao}.mp4"
out = os.path.join(od, nome)
if os.path.exists(out):
    sys.exit(f"já existe: {out} (use outra --versao)")
base = ["ffmpeg", "-v", "error", "-y"] + ent
# 1ª passada: medir
m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y"] + ent + ["-filter_complex", ";".join(fl) + ";[v]nullsink;[mx]loudnorm=I=-14:TP=-1:LRA=11:print_format=json[ao]",
                           "-map", "[ao]", "-f", "null", "-"], capture_output=True, text=True).stderr
if "input_i" not in m:
    sys.exit(m[-3000:])
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.89:level=false")
subprocess.run(base + ["-filter_complex", ";".join(fl) + f";[mx]{ln},aresample=48000[ao]", "-map", "[v]", "-map", "[ao]",
                       "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30",
                       "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
print(f"ok: {out} · {total:.2f}s · emendas {cut1:.3f}s e {cut2:.3f}s · música {mg:+.1f} dB · medido antes I={j['input_i']}")
