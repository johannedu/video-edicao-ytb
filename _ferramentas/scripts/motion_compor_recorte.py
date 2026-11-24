"""Junta a camada de motion com texto atrás da pessoa: ATRÁS → pessoa recortada (câmera + máscara) → FRENTE.

Uso: python motion_compor_recorte.py <pasta do vídeo> <versão NN>
Lê:   _CLAUDE/motion/renders/atras_vNN.mov e frente_vNN.mov (HyperFrames, ProRes 4444 com alfa),
      _CLAUDE/motion/recorte/mascara.mkv (recorte_pessoa.py), _CLAUDE/midia/*_30fps.mp4 + cortes (1 segmento).
Grava: _CLAUDE/motion/renders/motion_vNN.mov (ProRes 4444 com alfa) — registrar com motion_registrar.py.
Fora do texto atrás, a pessoa recortada cobre a câmera com os mesmos pixels (invisível). Exige câmera parada 1,0×.
"""
import sys, os, glob, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import estado
from tempo import s2f

pasta, v = sys.argv[1], sys.argv[2]
d = estado.ler(pasta)
s = d["cortes"]["segmentos"][0]
f0, f1 = s2f(s["inicio"]), s2f(s["fim"])
m = os.path.join(pasta, "_CLAUDE", "motion")
midia = glob.glob(os.path.join(pasta, "_CLAUDE", "midia", "*_30fps.mp4"))[0]
r = os.path.join(m, "renders")
fc = (f"[1:v]trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS,format=rgba[cam];"
      f"[2:v]format=gray,setpts=PTS-STARTPTS[mk];"
      f"[cam][mk]alphamerge[pes];"
      f"[0:v]format=rgba[at];[at][pes]overlay=0:0:format=auto:eof_action=pass[a1];"
      f"[3:v]format=rgba[fr];[a1][fr]overlay=0:0:format=auto:eof_action=pass,format=yuva444p10le[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(r, f"atras_v{v}.mov"), "-i", midia,
                "-i", os.path.join(m, "recorte", "mascara.mkv"), "-i", os.path.join(r, f"frente_v{v}.mov"),
                "-filter_complex", fc, "-map", "[out]", "-frames:v", str(f1 - f0), "-r", "30",
                "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", os.path.join(r, f"motion_v{v}.mov")], check=True)
print(f"motion_v{v}.mov · {f1 - f0} quadros")
