"""Confere quadro a quadro as bordas (entrada e saída) de cada animação no vídeo já montado.

Uso: python conferir_bordas.py <pasta do vídeo> <video montado.mp4> [--janela 0.3] [--palcos 2,enfase]
Para cada item (dos palcos pedidos; padrão: todos), tira os quadros de [início−janela, início+janela] e
[fim−janela, fim+janela], um a cada 2 frames, e monta uma tira por borda em _CLAUDE/motion/bordas/.
Pega erros que a folha de quadros-chave não pega: duplicação da câmera na tela dividida, flash de um quadro,
peça que vaza para o segmento vizinho, buraco transparente entre duas telas cheias.
Obrigatório antes de mostrar o motion (e depois de qualquer mudança em tela dividida ou desfoque).
"""
import sys, os, subprocess, argparse, shutil
sys.path.insert(0, os.path.dirname(__file__))
from tempo import tc
import estado

FONTE = "C\\:/Windows/Fonts/arialbd.ttf"
ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("video")
ap.add_argument("--janela", type=float, default=0.3)
ap.add_argument("--palcos", default="")
a = ap.parse_args()
d = estado.ler(a.pasta)
quer = set(x.strip() for x in a.palcos.split(",") if x.strip())
od = os.path.join(a.pasta, "_CLAUDE", "motion", "bordas")
shutil.rmtree(od, ignore_errors=True)
os.makedirs(od)
n = 0
for it in d["motions"]["itens"]:
    if quer and str(it.get("palco")) not in quer:
        continue
    for nome, t in (("ini", it["inicio"]), ("fim", it["fim"])):
        t0 = max(0, t - a.janela)
        dur = 2 * a.janela
        rot = f"{it['id']} {nome} {tc(t)}".replace(":", "\\:").replace(",", "\\,")
        saida = os.path.join(od, f"{it['id']}_{nome}.jpg")
        k = int(round(dur * 30 / 2))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", a.video,
                        "-vf", f"select='not(mod(n\\,2))',scale=180:320,drawtext=fontfile='{FONTE}':fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.7:x=4:y=h-th-4:text='%{{pts\\:hms}}',tile={k}x1:padding=3:color=0x111111:margin=0",
                        "-frames:v", "1", "-q:v", "4", saida], check=True)
        n += 1
print(f"{n} tiras em {od}")
