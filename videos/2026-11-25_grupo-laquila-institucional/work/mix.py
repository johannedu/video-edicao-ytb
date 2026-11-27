"""Mixa narração + trilha + efeitos e junta ao vídeo. Rodar dentro da pasta do vídeo.
Uso: python work/mix.py <versão>   (ex.: v01)"""
import subprocess, sys
V = sys.argv[1] if len(sys.argv) > 1 else "v01"
R = "C:/Users/deuse/OneDrive/Documentos/edicao-video-ytb/"
S = R + "sfx/"
M = R + "musicas/ES_Sparsio - Christoffer Moe Ditlevsen.mp3"
W = S + "whoosh/"; C = S + "click/"; P = S + "pop/"; X = S + "extras/"; I = S + "impact/"; RS = S + "riser/"
TR = W + "ES_Designed, Whoosh, Medium Transition - Epidemic Sound.wav"
AIRY = W + "ES_Designed, Whoosh, Soft Airy - Epidemic Sound.wav"
SWB = W + "ES_Swooshes, Swish, Short, Bright, Fast, Flyby - Epidemic Sound.wav"
SWT = W + "ES_Swooshes, Swish, Short, Tonal Flyby - Epidemic Sound.wav"
GLASS = P + "ES_User Interface, Click, Pops, Glass, UI, Pops - Epidemic Sound.wav"
BUB = P + "ES_User Interface, Click, UI Buttons, Bubbly, Select - Epidemic Sound.wav"
BUBO = P + "ES_User Interface, Click, UI Buttons, Bubbly, Option - Epidemic Sound.wav"
NOTIF = P + "ES_Games, Video, Menu UI, Notification 02 - Epidemic Sound.wav"
CHIME = X + "ES_Musical, Chime, Twinkle, Wood, Positive 04 - Epidemic Sound.wav"
SHIM = X + "ES_Magic, Shimmer, Shing, Ringing Chime - Epidemic Sound.wav"
BOOM = I + "ES_Designed, Boom, Cinematic Hit, Low Boom - Epidemic Sound.wav"
THUD = I + "ES_Designed, Impact, Glitch Impact, Thud 02 - Epidemic Sound.wav"
LOW = I + "ES_Rubber, Impact, Balloon, Hit, Short, Deep - Epidemic Sound.wav"
STAMP = X + "ES_Office Supplies, Rubber Stamp, Document 01 - Epidemic Sound.wav"

ev = [
    (0.05, AIRY, -20),
    (1.17, GLASS, -21), (1.40, GLASS, -22), (1.62, GLASS, -23),
    (3.66, THUD, -19),
    (4.24, BUBO, -14), (4.36, SWB, -19), (4.62, CHIME, -20),
    (4.95, TR, -14), (5.50, AIRY, -19), (6.52, CHIME, -18),
    (7.50, TR, -14), (7.78, SWT, -17), (8.91, NOTIF, -13),
    (9.65, TR, -14),
    (12.30, LOW, -17), (12.75, TR, -14),
    (13.35, BUBO, -16), (13.60, GLASS, -21), (13.80, GLASS, -22), (14.00, GLASS, -23),
    (14.88, GLASS, -15),
    (16.10, W + "ES_Swooshes, Whoosh, Short, Deep Reversed, Dry - Epidemic Sound.wav", -16), (16.50, LOW, -18),
    (16.83, BUB, -19), (16.99, BUB, -19), (17.15, BUB, -19), (17.31, BUB, -19), (17.47, BUB, -19),
    (18.30, RS + "ES_Designed, Riser, Short, Fast, Build Up, Suspenseful - Epidemic Sound.wav", -16),
    (19.56, BOOM, -10), (19.62, SHIM, -16),
    (20.95, TR, -15), (21.00, BUBO, -16), (23.29, C + "click_03_click.wav", -12),
    (24.60, TR, -15), (25.08, BUBO, -15), (25.86, BUBO, -15), (26.78, BUBO, -15), (27.54, BUBO, -15),
    (28.35, SWB, -16), (28.75, GLASS, -14), (28.80, SHIM, -20),
    (29.30, TR, -14), (30.25, AIRY, -19), (31.89, AIRY, -19), (33.57, AIRY, -19),
    (34.47, STAMP, -15),
    (35.10, W + "ES_Swooshes, Whoosh, Deep, Low, Cinematic - Epidemic Sound.wav", -14),
    (35.97, W + "ES_Swooshes, Whoosh, Short, Snare - Epidemic Sound.mp3", -15),
    (37.10, AIRY, -19),
    (39.12, TR, -14), (39.43, BUBO, -16), (40.39, BUBO, -16), (40.54, SWB, -19), (40.74, CHIME, -17),
    (41.25, TR, -14), (42.68, BOOM, -11), (42.74, SHIM, -15),
]
# pilha de casos caindo
n0, n1 = 9.84 + 0.3 - 0.05 + 0.32, 12.0 + 0.3 + 0.32
for i in range(9):
    ev.append((n0 + (n1 - n0) * i / 9, P + f"pop_0{1 + i % 4}_pop.wav", -21))
# etapas do ritmo e colunas da estrutura
for i in range(5): ev.append((32.14 + 0.1 + i * 0.26, C + f"click_0{1 + i}_click.wav", -20))
for i in range(4): ev.append((33.72 + 0.05 + i * 0.14, P + f"pop_0{1 + i}_pop.wav", -21))
# semana marcada
for i in range(7): ev.append((37.98 + 0.3 + i * 0.11, C + f"click_0{3 + i % 5}_click.wav", -21))
# tags finais
for i in range(4): ev.append((45.28 + 0.9 + i * 0.12, GLASS, -25))

# fala nova: tempos pensados na fala antiga são remapeados palavra a palavra
import json
_a = [p['s'] for p in json.load(open('work/palavras_v01_antiga.json', encoding='utf-8'))]
_b = [p['s'] for p in json.load(open('public/palavras.json', encoding='utf-8'))]
def remap(t):
    x = t - 0.3
    if x <= _a[0]: return t + _b[0] - _a[0]
    for k in range(1, len(_a)):
        if x <= _a[k]:
            f = (x - _a[k-1]) / (_a[k] - _a[k-1]); return _b[k-1] + f * (_b[k] - _b[k-1]) + 0.3
    return t + _b[-1] - _a[-1]
ev = [(max(0, remap(t)), f, db) for t, f, db in ev]
D = 46.283
args = ["ffmpeg", "-v", "error", "-y", "-i", "public/narracao.wav", "-i", M]
for _, f, _ in ev: args += ["-i", f]
fc = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay=300|300,apad=whole_dur=%s,asplit=2[voz][sc]" % D,
      "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:%s,volume=-20dB,afade=t=in:d=0.5,afade=t=out:st=%s:d=1.6[mus0]" % (D, D - 1.7),
      "[mus0][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[mus]"]
lab = []
for i, (t, f, db) in enumerate(ev):
    ms = int(t * 1000)
    fc.append(f"[{i + 2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={db}dB,adelay={ms}|{ms}[e{i}]"); lab.append(f"[e{i}]")
fc.append("[voz][mus]" + "".join(lab) + f"amix=inputs={len(ev) + 2}:normalize=0:duration=first,atrim=0:{D},loudnorm=I=-14:TP=-1.5:LRA=11[out]")
args += ["-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", "work/mix.wav"]
subprocess.run(args, check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"work/motion_{V}.mp4", "-i", "work/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "256k", "-shortest", f"render/grupo-laquila-institucional_{V}.mp4"], check=True)
print("ok", len(ev), "efeitos")


