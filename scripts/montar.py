"""Monta o vídeo a partir do estado (sem programa de edição). Cada etapa acrescenta uma camada.

Uso: python montar.py <pasta do vídeo> <etapa> [--final] [--sem_marcadores]
  <etapa>  nome que vai no arquivo (cortes, motion-legendas, camera, som, final)
  --final  1080×1920, qualidade alta, sem contador nem marcadores (só na edit-som)
Saída: Renders/<projeto>_<etapa>_vNN.mp4 (nunca sobrescreve) e _CLAUDE/renders/<mesmo nome>.json com o mapa
       sequência ↔ origem (o tempo_revisao.py usa esse mapa).
Camadas hoje: cortes (segmentos do arquivo normalizado) + marcadores + contador M:SS,d.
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
for i, m in enumerate(mapa):
    n = s2f(m["origem_fim"]) - s2f(m["origem_ini"])
    dur = f2s(n)
    fl.append(f"[0:v]trim=start_frame={s2f(m['origem_ini'])}:end_frame={s2f(m['origem_fim'])},setpts=PTS-STARTPTS[v{i}]")
    fl.append(f"[0:a]atrim=start={m['origem_ini']:.5f}:end={m['origem_fim']:.5f},asetpts=PTS-STARTPTS,"
              f"afade=t=in:d={1/FPS:.4f},afade=t=out:st={dur - 1/FPS:.4f}:d={1/FPS:.4f}[a{i}]")
fl.append("".join(f"[v{i}][a{i}]" for i in range(len(mapa))) + f"concat=n={len(mapa)}:v=1:a=1[vc][ac]")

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
cmd = ["ffmpeg", "-v", "error", "-y", "-i", fonte_video, "-/filter_complex", script, "-map", "[vo]", "-map", "[ac]",
       *venc, "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida]
subprocess.run(cmd, check=True)
json.dump({"render": nome, "versao_cortes": d["cortes"]["versao"], "duracao": dur_seq, "mapa": mapa,
           "marcadores": [{"id": mk["id"], "seq": round(origem_para_seq(mk["tempo"]), 2)} for mk in d.get("marcadores", [])]},
          open(os.path.join(a.pasta, "_CLAUDE", "renders", nome + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"ok: {saida} · {tc(dur_seq)} · {len(mapa)} segmentos")
