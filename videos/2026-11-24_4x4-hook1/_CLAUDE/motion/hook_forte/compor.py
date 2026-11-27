"""Protótipo hook forte (hook 1): fundo azul chapado + pessoa recortada + título gigante atrás da cabeça.
Uso: python compor.py <pasta q/> <saida_dir> [quadro_unico]
"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

Q, OUT = sys.argv[1], sys.argv[2]
SO = int(sys.argv[3]) if len(sys.argv) > 3 else None
os.makedirs(OUT, exist_ok=True)
RAIZ = "C:/Users/deuse/OneDrive/Documentos/edicao-video-ytb/fontes/"
HEL = RAIZ + "HelveticaNeue Bold.ttf"
PLAY = RAIZ + "static/PlayfairDisplay-SemiBoldItalic.ttf"
W, H = 1080, 1920
AZUL = (1, 80, 240)
BRANCO = (255, 255, 255)
N_COMP = 85          # quadros compostos (0..79); 78-79 = flash negativo
CORTE_AZUL = 12      # 0,4 s: entra o fundo azul
F_2027 = 22          # 0,72 s
F_SETE = 40          # 2026 -> 2027
F_COMECA = 50        # 1,66 s
F_AGORA = 66         # 2,2 s
FX, FY = 580, 660    # rosto no bruto


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def camera(img, s, ty, travar=True):
    bw, bh = W / s, H / s
    l = FX - 540 / s
    t = FY - ty / s
    if travar:
        l = min(max(l, 0), 1080 - bw)
        t = min(max(t, 0), 1920 - bh)
        return img.resize((W, H), Image.BICUBIC, box=(l, t, l + bw, t + bh))
    return img.transform((W, H), Image.AFFINE, (1 / s, 0, l, 0, 1 / s, t), resample=Image.BICUBIC)


def fonte(path, size):
    return ImageFont.truetype(path, size)


def medir(txt, f, track):
    return sum(f.getlength(c) for c in txt) + track * f.size * (len(txt) - 1)


def tamanho_para(txt, path, largura, track):
    s = 300
    return int(s * largura / medir(txt, fonte(path, s), track))


def desenhar(layer, txt, path, size, cx, y_base, track, alfas, dys=None, blur_v=0):
    """Desenha letra por letra; alfas[i] 0..1; dys[i] deslocamento vertical; y_base = linha de base."""
    f = fonte(path, size)
    tot = medir(txt, f, track)
    x = cx - tot / 2
    asc = f.getmetrics()[0]
    tmp = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    for i, c in enumerate(txt):
        a = alfas[i] if isinstance(alfas, (list, tuple)) else alfas
        dy = (dys[i] if dys else 0)
        if a > 0.01:
            d.text((x, y_base - asc + dy), c, font=f, fill=BRANCO + (int(255 * a),))
        x += f.getlength(c) + track * size
    if blur_v > 0.5:
        arr = np.asarray(tmp).astype(np.float32)
        k = int(blur_v)
        acc = np.zeros_like(arr)
        for o in range(-k, k + 1):
            acc += np.roll(arr, o, axis=0)
        tmp = Image.fromarray((acc / (2 * k + 1)).astype(np.uint8))
    layer.alpha_composite(tmp)


FUNDO = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fundo_preto.png")).convert("RGBA")

# ---------- topo da cabeça na câmera do fundo azul ----------
def s_azul(i):
    return 1.30 + 0.0015 * (i - CORTE_AZUL)

TY_AZUL = 1160
topos = []
for i in range(CORTE_AZUL, N_COMP, 6):
    m = camera(Image.open(f"{Q}/m{i:03d}.png"), s_azul(i), TY_AZUL, False)
    a = np.asarray(m)[:, 380:780] > 128
    rows = np.where(a.any(axis=1))[0]
    topos.append(rows[0] if len(rows) else 700)
TOPO = int(np.median(topos))
print("topo cabeça", TOPO)

# ---------- layout ----------
L1_BASE = 560                                    # linha de base do título de cima (ADVOGADO / COMEÇA)
L1_SIZE = tamanho_para("ADVOGADO,", HEL, 960, -0.035)
G_SIZE = tamanho_para("2027", HEL, 1000, -0.04)  # número gigante
G_BASE = TOPO + int(G_SIZE * 0.30)               # base dos dígitos entra atrás do boné
A_SIZE = tamanho_para("agora.", PLAY, 980, 0.0)
A_BASE = TOPO + int(A_SIZE * 0.22)
ROT_Y = L1_BASE - L1_SIZE * 0.72 - 40                             # rótulo pequeno
print("tamanhos", L1_SIZE, G_SIZE, A_SIZE)


def letras_fade(txt, f0, i, passo=1, dur=3):
    return [ease((i - f0 - k * passo) / dur) for k in range(len(txt))]


def quadro(i):
    if i < CORTE_AZUL:
        img = camera(Image.open(f"{Q}/q{i:03d}.png").convert("RGB"), 1.35, 720).convert("RGBA")
        front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        al = letras_fade("ADVOGADO,", -2, i, passo=1, dur=3)
        # sombra leve para leitura sobre a janela
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        desenhar(sh, "ADVOGADO,", HEL, L1_SIZE, 540, 330 + 6, -0.035, al)
        sh = Image.fromarray((np.asarray(sh) * np.array([0, 0, 0, 0.45])).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
        img.alpha_composite(sh)
        desenhar(front, "ADVOGADO,", HEL, L1_SIZE, 540, 330, -0.035, al)
        img.alpha_composite(front)
        return img.convert("RGB")

    s = s_azul(i)
    foto = camera(Image.open(f"{Q}/q{i:03d}.png").convert("RGB"), s, TY_AZUL, False)
    m = camera(Image.open(f"{Q}/m{i:03d}.png"), s, TY_AZUL, False).filter(ImageFilter.GaussianBlur(1.2))
    base = FUNDO.copy()
    atras = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    frente = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # saída do bloco 1 (rolagem para cima) a partir de F_COMECA
    sai = ease((i - F_COMECA) / 4) if i >= F_COMECA else 0
    up = -260 * sai
    blur_sai = 10 * math.sin(math.pi * min(sai, 1)) if 0 < sai < 1 else 0

    if sai < 1:
        a1 = 1 - sai
        desenhar(frente, "ADVOGADO,", HEL, L1_SIZE, 540, L1_BASE + up, -0.035, a1, blur_v=blur_sai)
        if i >= F_2027 + 2:
            txt = "RECESSO FORENSE  ·  20/12 A 20/01"
            n = min(len(txt), (i - F_2027 - 2) * 3)
            desenhar(frente, txt[:n], HEL, 30, 540, ROT_Y + up, 0.12, 0.85 * a1)
        if i >= F_2027:
            dig = "2026" if i < F_SETE else "2027"
            al, dys = [], []
            for k in range(4):
                p = ease((i - F_2027 - 2 * k) / 4)
                al.append(p * a1)
                dys.append(140 * (1 - p) + up)
            # troca 6 -> 7: o 6 sobe e sai, o 7 sobe de baixo
            if F_SETE - 4 <= i < F_SETE:
                p = ease((i - (F_SETE - 4)) / 4)
                al[3] = 1 - p; dys[3] = -160 * p + up
            elif F_SETE <= i < F_SETE + 5:
                p = ease((i - F_SETE) / 4)
                al[3] = p * a1; dys[3] = 160 * (1 - p) + up
            bv = 0
            if i < F_2027 + 10 or F_SETE - 4 <= i < F_SETE + 5:
                bv = 6
            desenhar(atras, dig, HEL, G_SIZE, 540, G_BASE, -0.04, al, dys, blur_v=max(bv, blur_sai))

    if i >= F_COMECA:
        p = ease((i - F_COMECA) / 4)
        desenhar(frente, "COMEÇA", HEL, L1_SIZE, 540, L1_BASE + 220 * (1 - p), -0.035, p,
                 blur_v=10 * (1 - p) if p < 1 else 0)
    if i >= F_AGORA:
        al = letras_fade("agora.", F_AGORA, i, passo=2, dur=4)
        dys = [30 * (1 - a) for a in al]
        desenhar(atras, "agora.", PLAY, A_SIZE, 540, A_BASE, 0.0, al, dys)

    base.alpha_composite(atras)
    # sombra suave da pessoa para separar do azul
    sh = m.filter(ImageFilter.GaussianBlur(25)).point(lambda v: int(v * 0.30))
    base.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 0),) * 3 + (sh,)))
    pessoa = foto.convert("RGBA")
    pessoa.putalpha(m)
    base.alpha_composite(pessoa)
    base.alpha_composite(frente)
    out = base.convert("RGB")
    if i >= N_COMP - 2:
        out = ImageOps.invert(out)
    return out


rng = [SO] if SO is not None else range(N_COMP)
for i in rng:
    quadro(i).save(f"{OUT}/c{i:03d}.png")
    if i % 10 == 0:
        print(i, flush=True)
print("ok")
