"""Normaliza o bruto do iPhone para o fluxo: 30 fps constantes, rotação aplicada, SDR, áudio intacto.

Uso: python normalizar.py <bruto> <pasta do vídeo> [--resolucao 1440x2560] [--preset medium]
--resolucao: largura final quando o bruto é maior (padrão 1080). Reduz já na entrada, antes do tonemap.
Saída: _CLAUDE/midia/<nome>_30fps.mp4 e _CLAUDE/midia/<nome>_16k.wav (mono 16 kHz, para transcrição e medidas).
- Se o bruto já é 30 fps constantes, SDR, sem rotação: copia os fluxos sem reencodar (zero perda).
- Senão: reencoda o vídeo (libx264 crf 14, 30 fps CFR); HDR → SDR por tonemap só quando necessário. Áudio copiado.
Sem filtro de cor. Confere a duração antes/depois (diferença > 1 frame vira erro).
"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from inventario import inventario

import argparse
_ap = argparse.ArgumentParser()
_ap.add_argument("bruto"); _ap.add_argument("pasta")
_ap.add_argument("--resolucao", default=None); _ap.add_argument("--preset", default="medium")
_a = _ap.parse_args()
bruto, pasta = _a.bruto, _a.pasta
i = inventario(bruto)
nome = os.path.splitext(os.path.basename(bruto))[0]
md = os.path.join(pasta, "_CLAUDE", "midia")
os.makedirs(md, exist_ok=True)
saida = os.path.join(md, f"{nome}_30fps.mp4")
wav = os.path.join(md, f"{nome}_16k.wav")
if os.path.exists(saida):
    raise SystemExit(f"ERRO: {saida} já existe; nada foi sobrescrito.")

hdr = any(a.startswith("HDR") for a in i["alertas"])
cfr30 = abs(i["fps_r"] - 30) < 0.05 and abs(i["fps_media"] - 30) < 0.05
# Bruto maior que 1080 de largura (ex.: iPhone em 4K) desce para 1080×1920, como os demais vídeos
# (pedido de Johann em 19/11: 4K deixava a normalização lenta demais).
LARG = int(_a.resolucao.lower().split("x")[0]) if _a.resolucao else 1080  # --resolucao muda a largura final
grande = min(i["largura"], i["altura"]) > LARG
if cfr30 and not hdr and not i["rotacao"] and not grande:
    cmd = ["ffmpeg", "-v", "error", "-i", bruto, "-map", "0:v:0", "-map", "0:a:0", "-c", "copy",
           "-movflags", "+faststart", saida]
    modo = "cópia sem reencodar"
else:
    vf = ([f"scale={LARG}:-2:flags=lanczos"] if grande else []) + ["fps=30"]
    if hdr:
        tam = f"w={LARG}:h=-2:filter=lanczos:" if grande else ""
        vf = [f"zscale={tam}t=linear:npl=100", "format=gbrpf32le", "zscale=p=bt709", "tonemap=hable:desat=0",
              "zscale=t=bt709:m=bt709:r=tv", "format=yuv420p", "fps=30"]
    cmd = ["ffmpeg", "-v", "error", "-i", bruto, "-map", "0:v:0", "-map", "0:a:0", "-vf", ",".join(vf),
           "-c:v", "libx264", "-crf", "14", "-preset", _a.preset, "-pix_fmt", "yuv420p",
           "-c:a", "copy", "-movflags", "+faststart", saida]
    modo = "reencodado (30 fps CFR" + (", HDR→SDR" if hdr else "") + ")"
subprocess.run(cmd, check=True)
subprocess.run(["ffmpeg", "-v", "error", "-i", saida, "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", wav], check=True)

o = inventario(saida)
if abs(o["duracao"] - i["duracao"]) > 1 / 30 + 0.01:
    raise SystemExit(f"ERRO: duração mudou ({i['duracao']:.3f} → {o['duracao']:.3f})")
print(f"{modo}: {saida}")
print(f"duração {o['duracao']:.3f}s · {o['largura']}×{o['altura']} · fps {o['fps_media']} · alertas: {o['alertas'] or 'nenhum'}")
print(f"áudio 16k: {wav}")
