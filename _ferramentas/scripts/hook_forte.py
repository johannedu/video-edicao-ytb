"""Hook forte do minimalista (aprovado 26/11, estilo-motion.md §0): fundo real → corte para preto quadriculado
com a pessoa recortada e título gigante atrás da cabeça → flash de negativo → volta para o render antigo.

Uso (rodar com _ferramentas/.venv/Scripts/python.exe, que tem rembg e onnxruntime-gpu):
  python hook_forte.py <pasta do vídeo> mascara      # extrai os quadros (seguindo os cortes) e recorta a pessoa (u2net_human_seg, rápido)
  python hook_forte.py <pasta do vídeo> remascara    # recorte preciso (birefnet-portrait) que pega o objeto na mão; usa a placa NVIDIA (~4 s/quadro)
  python hook_forte.py <pasta do vídeo> compor [q]   # gera os quadros finais em hook_forte/comp/ (ou só o quadro q, para conferir)
  python hook_forte.py <pasta do vídeo> montar <render_base.mp4> <saida.mp4>   # troca os quadros 0..volta-1 do render e mixa os whooshes
Tudo o que é gerado (quadros/, mascaras_*/, comp/, placa.png) fica fora do Git e sai de novo destes comandos.

Config: <pasta>/_CLAUDE/motion/hook_forte/hook_forte.json
  {"corte": 16,            # quadro em que entra o preto (0 = começa já no preto; leva2 hooks 2 e 4)
   "volta": 90,            # 1º quadro do render base depois do hook (os 2 anteriores viram flash de negativo)
   "blocos": [             # cada bloco sai rolando para cima quando o próximo começa
     {"f": 16, "topo": [["ADVOGADO,", -2]],              # linha de cima: palavras e quadro em que entram (quebra em 2 linhas se ficar pequena)
      "grande": {"t": "O ANO", "f": 16, "fonte": "hel", "passo": 2},   # hel = sobe com desfoque; play = itálica letra a letra
      "rotulo": {"t": "RECESSO FORENSE  ·  20/12 A 20/01", "f": 20}}],
   # opcionais (leva2, 26/11, quando o hook tem um objeto que precisa aparecer):
   "mesa": {"y": 1400, "livro": [x0, x1, topo]},   # sem zoom no preto; da borda da mesa para baixo (e o retângulo do livro) fica o vídeo real
   "ty": 720, "grande_max": 380,                   # altura do rosto na saída e tamanho máximo do título gigante
   "modelo": "birefnet-portrait",                  # usa as máscaras do 'remascara' em vez das do u2net
   "placa": true, "placa_area": [x0,y0,x1,y1], "placa_trecho": [ini, fim],   # soma o que difere do fundo vazio (mediana do bruto) nessa área
   "remendos": [{"de": 126, "ate": 154, "usar": [155, 156], "area": [...], "encolher": 15}]}   # falha pontual do modelo: une com quadros bons
Quadros contados no tempo da sequência (o preto pode atravessar um corte). Coordenadas de mesa/placa/remendo em px do bruto.
Rosto: do camera/rosto.json, se existir; senão, estimado pela máscara.
"""
import sys, os, json, math, subprocess, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

sys.path.insert(0, os.path.dirname(__file__))
import estado

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HEL = os.path.join(RAIZ, "fontes", "HelveticaNeue Bold.ttf")
PLAY = os.path.join(RAIZ, "fontes", "static", "PlayfairDisplay-SemiBoldItalic.ttf")
W, H = 1080, 1920
BRANCO = (255, 255, 255)
AZUL = np.array([1, 80, 240], np.float32)

pasta, modo = sys.argv[1], sys.argv[2]
DIR = os.path.join(pasta, "_CLAUDE", "motion", "hook_forte")
Q = os.path.join(DIR, "quadros")
C = os.path.join(DIR, "comp")
cfg = json.load(open(os.path.join(DIR, "hook_forte.json"), encoding="utf-8"))
d = estado.ler(pasta)
from tempo import s2f
N = cfg["volta"]
CORTE = cfg["corte"]


# ---------------------------------------------------------------- remáscara (modelo preciso, sobre os quadros já extraídos)
if modo == "remascara":
    # birefnet-portrait pega o objeto na mão (livro) inteiro; ~10–20 s/quadro na CPU (leva2, 26/11)
    import onnxruntime as ort
    from rembg import new_session, remove
    nome = cfg.get("modelo", "birefnet-portrait")
    sess = new_session(nome, providers=["CPUExecutionProvider"])
    try:   # placa NVIDIA (onnxruntime-gpu 1.25.1 + CUDA 12 + cuDNN 9.10 no .venv): ~4 s/quadro contra 10–20 s na CPU
        ort.preload_dlls()
        onnx = os.path.expanduser(f"~/.rembg/models/{nome}/{nome}.onnx")
        sess.inner_session = ort.InferenceSession(onnx, providers=[("CUDAExecutionProvider", {"cudnn_conv_algo_search": "HEURISTIC"}),
                                                                   "CPUExecutionProvider"])
    except Exception as e:
        print("sem placa, na CPU:", e)
    print("provedores:", sess.inner_session.get_providers(), flush=True)
    MB = os.path.join(DIR, "mascaras_" + cfg.get("modelo", "birefnet-portrait"))
    os.makedirs(MB, exist_ok=True)
    for i in range(N):
        dst = os.path.join(MB, f"m{i:03d}.png")
        if os.path.exists(dst):
            continue
        remove(Image.open(os.path.join(Q, f"q{i:03d}.png")).convert("RGB"), session=sess, only_mask=True).convert("L").save(dst)
        print(i + 1, "/", N, flush=True)
    print("remascara ok")
    sys.exit()

# ---------------------------------------------------------------- máscara
if modo == "mascara":
    # quadros no tempo da SEQUÊNCIA: segue os cortes (o preto pode atravessar um corte, leva2 hook 2)
    from rembg import new_session, remove
    os.makedirs(Q, exist_ok=True)
    midia = glob.glob(os.path.join(pasta, "_CLAUDE", "midia", "*_30fps.mp4"))[0]
    sess = new_session("u2net_human_seg")
    i = 0
    for s in d["cortes"]["segmentos"]:
        if i >= N:
            break
        f0, f1 = s2f(s["inicio"]), s2f(s["fim"])
        n = min(f1 - f0, N - i)
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", midia, "-vf",
                                f"trim=start_frame={f0}:end_frame={f0 + n},setpts=PTS-STARTPTS",
                                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        for _ in range(n):
            buf = dec.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                break
            img = Image.frombuffer("RGB", (W, H), buf)
            img.save(os.path.join(Q, f"q{i:03d}.png"))
            remove(img, session=sess, only_mask=True).convert("L").save(os.path.join(Q, f"m{i:03d}.png"))
            i += 1
        dec.wait()
    print("mascara ok", i)
    sys.exit()

# rosto: do rosto.json da câmera, se já existir; senão, estimado pela máscara do 1º quadro preto
rp = os.path.join(pasta, "_CLAUDE", "camera", "rosto.json")
if os.path.exists(rp):
    rosto = json.load(open(rp))
    FX, FY = rosto["cx"][0], rosto["cy"][0]
else:
    _m = np.asarray(Image.open(os.path.join(Q, f"m{CORTE:03d}.png"))) > 128
    _rows = np.where(_m[:, 240:840].any(axis=1))[0]
    _top = int(_rows[0])
    _faixa = _m[_top + 60:_top + 260]
    _xs = np.where(_faixa.any(axis=0))[0]
    FX = float(np.mean(np.where(_faixa)[1])) if len(_xs) else 540.0
    FY = float(_top + 165)
    print(f"rosto estimado pela máscara: ({FX:.0f}, {FY:.0f})")


# ---------------------------------------------------------------- montar
if modo == "montar":
    base, saida = sys.argv[3], sys.argv[4]
    sfx = os.path.join(RAIZ, "sfx", "whoosh")
    w1 = os.path.join(sfx, "ES_Designed, Whoosh, Medium Transition - Epidemic Sound.wav")
    w2 = os.path.join(sfx, "ES_Designed, Whoosh, Soft Airy - Epidemic Sound.wav")
    ins = ["-framerate", "30", "-i", os.path.join(C, "c%03d.png"), "-i", base, "-i", w1]
    fc = ["[0:v]format=yuv420p,setsar=1[a]",
          f"[1:v]trim=start_frame={N},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[b]",
          "[a][b]concat=n=2:v=1:a=0[v]",
          f"[2:a]adelay={max(0, int(CORTE / 30 * 1000 - 70))}:all=1,volume=0.35[s0]"]
    mix = ["[1:a]", "[s0]"]
    for k, b in enumerate([b for b in cfg["blocos"][1:] if b["f"] > CORTE]):
        ins += ["-i", w2]
        fc.append(f"[{3 + k}:a]adelay={int(b['f'] / 30 * 1000 - 130)}:all=1,volume=0.28[s{k + 1}]")
        mix.append(f"[s{k + 1}]")
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first[au]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[au]",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-r", "30", saida],
                   check=True)
    print("montado", saida)
    sys.exit()


# ---------------------------------------------------------------- compor
def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def camera(img, s, ty, travar=True):
    bw, bh = W / s, H / s
    l, t = FX - 540 / s, FY - ty / s
    if travar:
        l = min(max(l, 0), 1080 - bw)
        t = min(max(t, 0), 1920 - bh)
        return img.resize((W, H), Image.BICUBIC, box=(l, t, l + bw, t + bh))
    return img.transform((W, H), Image.AFFINE, (1 / s, 0, l, 0, 1 / s, t), resample=Image.BICUBIC)


def fonte(path, size):
    return ImageFont.truetype(path, size)


def medir(txt, f, track):
    return sum(f.getlength(c) for c in txt) + track * f.size * (len(txt) - 1)


def tamanho_para(txt, path, largura, track, maximo):
    return min(maximo, int(300 * largura / medir(txt, fonte(path, 300), track)))


def desenhar(layer, txt, path, size, cx, y_base, track, alfas, dys=None, blur_v=0):
    f = fonte(path, size)
    x = cx - medir(txt, f, track) / 2
    asc = f.getmetrics()[0]
    tmp = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(tmp)
    for i, c in enumerate(txt):
        a = alfas[i] if isinstance(alfas, (list, tuple)) else alfas
        if a > 0.01:
            dr.text((x, y_base - asc + (dys[i] if dys else 0)), c, font=f, fill=BRANCO + (int(255 * a),))
        x += f.getlength(c) + track * size
    if blur_v > 0.5:
        arr = np.asarray(tmp).astype(np.float32)
        k = int(blur_v)
        acc = sum(np.roll(arr, o, axis=0) for o in range(-k, k + 1))
        tmp = Image.fromarray((acc / (2 * k + 1)).astype(np.uint8))
    layer.alpha_composite(tmp)


def fundo_preto():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.full((H, W, 3), 6, np.float32)
    grade = ((((x - 36) % 72) < 1.5) | (((y - 24) % 72) < 1.5)).astype(np.float32) * 0.11
    r = np.sqrt(((x - 540) / (0.75 * W)) ** 2 + ((y - 0.42 * H) / (0.60 * H)) ** 2)
    mask = np.where(r < 0.35, 1, np.clip((1 - r) / 0.65, 0, 1))
    img += (255 - img) * (grade * mask)[..., None]
    r2 = np.sqrt(((x - 540) / (0.70 * W)) ** 2 + ((y - 0.30 * H) / (0.45 * H)) ** 2)
    a = np.interp(r2, [0, 0.45, 0.75], [0.30, 0.09, 0.0])
    img = img * (1 - a[..., None]) + AZUL * a[..., None]
    r3 = np.sqrt(((x - 540) / (1.2 * W)) ** 2 + ((y - 960) / (0.9 * H)) ** 2)
    img = img * (1 - np.interp(r3, [0, 0.55, 1.0], [0, 0, 0.75])[..., None])
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


FUNDO = fundo_preto()
MESA = cfg.get("mesa")   # {"y": borda da mesa, "livro": [x0, x1, topo]} (px do bruto): mesa e livros ficam reais, sem zoom (leva2, 26/11)
TY = cfg.get("ty", 800 if MESA else 1160)


def s_preto(i):
    if MESA:
        return 1.0 + 0.0008 * (i - CORTE)
    return 1.30 + 0.0015 * (i - CORTE)


def camera_preto(img, s):
    """câmera do fundo preto. Com MESA: sem zoom, só trava na horizontal (a mesa vai de borda a borda)."""
    if not MESA:
        return camera(img, s, TY, False)
    bw = W / s
    l = min(max(FX - 540 / s, 0), 1080 - bw)
    t = FY - TY / s
    return img.transform((W, H), Image.AFFINE, (1 / s, 0, l, 0, 1 / s, t), resample=Image.BICUBIC)


def x_cabeca(s):
    if not MESA:
        return 540
    l = min(max(FX - 540 / s, 0), 1080 - W / s)
    return int((FX - l) * s)


_PLACA = None


def placa():
    """fundo vazio: mediana de ~80 quadros do bruto inteiro (câmera parada). Cache em hook_forte/placa.png."""
    global _PLACA
    if _PLACA is not None:
        return _PLACA
    pp = os.path.join(DIR, "placa.png")
    if not os.path.exists(pp):
        midia = glob.glob(os.path.join(pasta, "_CLAUDE", "midia", "*_30fps.mp4"))[0]
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", midia],
                                   capture_output=True, text=True).stdout)
        # mediana só dos quadros em que a pessoa NÃO está naquele ponto (máscara rembg); sem isso a camisa/livro entram na placa
        from rembg import new_session, remove
        sess = new_session("u2net_human_seg")
        fr, crus = [], []
        ini, fim = cfg.get("placa_trecho", [0, dur])   # trecho do bruto (s) em que o lugar do livro está livre
        for k in range(60):
            out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ini + (fim - ini) * (k + 0.5) / 60:.3f}", "-i", midia, "-frames:v", "1",
                                  "-vf", "scale=540:960", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            if len(out) != 540 * 960 * 3:
                continue
            img = np.frombuffer(out, np.uint8).reshape(960, 540, 3)
            mk = np.asarray(remove(Image.fromarray(img), session=sess, only_mask=True).convert("L"))
            mk = np.asarray(Image.fromarray(mk).filter(ImageFilter.MaxFilter(15))) > 40   # folga em volta da pessoa
            f = img.astype(np.float32)
            crus.append(f.copy())
            f[mk] = np.nan
            fr.append(f)
        st = np.stack(fr)
        livres = np.sum(~np.isnan(st[..., 0]), axis=0)[..., None]
        med = np.nanmedian(st, axis=0)
        cheio = np.median(np.stack(crus), axis=0)
        med = np.where((livres < 5) | np.isnan(med), cheio, med)   # ponto quase nunca livre: mediana comum
        Image.fromarray(med.astype(np.uint8)).resize((W, H), Image.BICUBIC).save(pp)
    _PLACA = np.asarray(Image.open(pp).convert("RGB")).astype(np.int16)
    return _PLACA


def objetos_colados(i, pessoa):
    """o que difere do fundo vazio e encosta na pessoa (livro na mão): diferença de cor + limpeza + componentes."""
    import cv2
    from scipy.ndimage import label, binary_dilation
    q = np.asarray(Image.open(f"{Q}/q{i:03d}.png").convert("RGB")).astype(np.int16)
    dif = np.abs(q - placa()).max(axis=2)
    fg = dif > cfg.get("placa_limiar", 38)
    verde = (q[..., 1] > q[..., 0] + 12) & (q[..., 1] > q[..., 2] + 12)   # planta
    fg &= ~verde
    if cfg.get("placa_area"):   # só onde o livro pode estar (fora disso a janela/planta reveladas viram mancha)
        x0, y0, x1, y1 = cfg["placa_area"]
        area = np.zeros_like(fg); area[y0:y1, x0:x1] = True
        fg &= area
    fg = fg.astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    lab, n = label(fg)
    perto = binary_dilation(pessoa, iterations=12)
    ids = np.unique(lab[perto & (lab > 0)])
    return np.isin(lab, ids[ids > 0])


def mascara_preto(i):
    """máscara da pessoa (buracos preenchidos: livro na mão) + mesa e livros, no quadro do bruto."""
    if cfg.get("modelo"):
        pm = lambda k: os.path.join(DIR, "mascaras_" + cfg["modelo"], f"m{k:03d}.png")
        m = Image.open(pm(i))
        jt = cfg.get("janela_temporal", 0)
        if jt and cfg.get("placa_area"):   # livro quase parado: na área dele, une com os quadros vizinhos (tapa falha do modelo)
            x0, y0, x1, y1 = cfg["placa_area"]
            a = np.asarray(m).copy()
            for k in range(max(0, i - jt), min(N, i + jt + 1)):
                if k != i:
                    a[y0:y1, x0:x1] = np.maximum(a[y0:y1, x0:x1], np.asarray(Image.open(pm(k)))[y0:y1, x0:x1])
            m = Image.fromarray(a)
        for r in cfg.get("remendos", []):   # {"de": i0, "ate": i1, "usar": [k...], "area": [x0,y0,x1,y1]}: falha pontual do modelo
            if r["de"] <= i <= r["ate"]:
                x0, y0, x1, y1 = r["area"]
                a = np.asarray(m).copy()
                qq = np.asarray(Image.open(f"{Q}/q{i:03d}.png").convert("RGB")).astype(np.int16)
                pagina = (qq.min(axis=2) > 135) & ((qq.max(axis=2) - qq.min(axis=2)) < 32)
                from scipy.ndimage import binary_opening
                verde = ~binary_opening(pagina, iterations=2)   # o remendo só acrescenta pixel com cara de página (claro, sem cor)
                for k in r["usar"]:   # borda encolhida: o livro do outro quadro está alguns px deslocado
                    mk = np.asarray(Image.open(pm(k)).filter(ImageFilter.MinFilter(r.get("encolher", 13)))).copy()
                    mk[verde] = 0
                    a[y0:y1, x0:x1] = np.maximum(a[y0:y1, x0:x1], mk[y0:y1, x0:x1])
                m = Image.fromarray(a)
    else:
        m = Image.open(f"{Q}/m{i:03d}.png")
    if not MESA:
        return m
    from scipy.ndimage import binary_fill_holes
    a = np.asarray(m) > 110
    if cfg.get("placa"):
        a = a | objetos_colados(i, a)
    a = binary_fill_holes(a)
    keep = a.astype(np.uint8) * 255
    keep[MESA["y"]:, :] = 255
    if MESA.get("livro"):
        x0, x1, y0 = MESA["livro"]
        keep[y0:, x0:x1] = 255
    return Image.fromarray(np.maximum(keep, np.asarray(m)))


topos = []
for i in range(CORTE, N, 6):
    m = camera_preto(Image.open(f"{Q}/m{i:03d}.png"), s_preto(i))
    xc = x_cabeca(s_preto(i))
    a = np.asarray(m)[:, max(0, xc - 200):xc + 200] > 128   # janela em volta da cabeça, na saída
    rows = np.where(a.any(axis=1))[0]
    topos.append(rows[0] if len(rows) else 900)
TOPO = int(np.median(topos))
L1_REAL, L1 = 330, 560
blocos = cfg["blocos"]
for b in blocos:
    linha = " ".join(w for w, _ in b["topo"])
    b["_linha"] = linha
    b["_linhas"] = [b["topo"]]
    b["_size"] = tamanho_para(linha, HEL, 960, -0.035, 165)
    if b["_size"] < 130 and len(b["topo"]) > 1:   # linha comprida: quebra em 2, equilibrando as letras
        tot = len(linha); melhor = None
        for k in range(1, len(b["topo"])):
            a1 = len(" ".join(w for w, _ in b["topo"][:k]))
            if melhor is None or abs(2 * a1 - tot) < abs(2 * melhor[1] - tot):
                melhor = (k, a1)
        k = melhor[0]
        b["_linhas"] = [b["topo"][:k], b["topo"][k:]]
        b["_size"] = min(tamanho_para(" ".join(w for w, _ in l), HEL, 960, -0.035, 165) for l in b["_linhas"])
    g = b.get("grande")
    if g:
        path = PLAY if g.get("fonte") == "play" else HEL
        g["_path"] = path
        g["_track"] = 0.0 if path == PLAY else -0.04
        g["_size"] = tamanho_para(g["t"], path, 980 if path == PLAY else 1000, g["_track"], cfg.get("grande_max", 420 if MESA else 480))
        g["_base"] = TOPO + int(g["_size"] * (0.22 if path == PLAY else 0.30))
if MESA:   # cabeça mais alta: a linha de cima sobe para ficar acima do título gigante
    tops = [b["grande"]["_base"] - b["grande"]["_size"] * (0.75 if b["grande"]["_path"] == PLAY else 0.72)
            for b in blocos if b.get("grande")]
    if tops:
        L1 = int(min(560, min(tops) - 45))
print("topo", TOPO, "L1", L1, [(b["_linha"], b["_size"], b.get("grande", {}).get("_size")) for b in blocos])


def alfas_linha(palavras, i):
    """alfa por letra de uma linha: cada palavra entra letra a letra a partir do seu quadro."""
    out = []
    for k, (w, f0) in enumerate(palavras):
        out += [ease((i - f0 - j) / 3) for j in range(len(w))]
        if k < len(palavras) - 1:
            out.append(0)
    return out


def desenhar_topo(layer, b, i, y, mult=1.0, blur_v=0):
    """linha(s) de cima; a última linha tem a base em y, a anterior fica uma linha acima."""
    n = len(b["_linhas"])
    for k, pal in enumerate(b["_linhas"]):
        yk = y - (n - 1 - k) * b["_size"] * 0.95
        al = [x * mult for x in alfas_linha(pal, i)]
        desenhar(layer, " ".join(w for w, _ in pal), HEL, b["_size"], 540, yk, -0.035, al, blur_v=blur_v)


def bloco_ativo(i):
    k = 0
    for n, b in enumerate(blocos):
        if i >= b["f"]:
            k = n
    return k


def desenhar_bloco(b, i, frente, atras, y_l1, saida):
    up = -260 * saida
    a1 = 1 - saida
    bs = 10 * math.sin(math.pi * saida) if 0 < saida < 1 else 0
    entra = ease((i - b["f"]) / 4) if (b is not blocos[0]) else 1
    dy_in = 220 * (1 - entra)
    desenhar_topo(frente, b, i, y_l1 + up + dy_in, a1 * (entra if b is not blocos[0] else 1),
                  blur_v=max(bs, 10 * (1 - entra) if entra < 1 else 0))
    r = b.get("rotulo")
    if r and i >= r["f"]:
        n = min(len(r["t"]), (i - r["f"]) * 3)
        desenhar(frente, r["t"][:n], HEL, 30, 540, y_l1 + up - (len(b["_linhas"]) - 1) * b["_size"] * 0.95 - b["_size"] * 0.72 - 40, 0.12, 0.85 * a1)
    g = b.get("grande")
    if g and atras is not None and i >= g["f"]:
        passo = g.get("passo", 2)
        als, dys, bv = [], [], 0
        for k in range(len(g["t"])):
            if g["_path"] == HEL:
                p = ease((i - g["f"] - passo * k) / 4)
                als.append(p * a1)
                dys.append(140 * (1 - p) + up)
                if p < 1 and p > 0:
                    bv = 6
            else:
                p = ease((i - g["f"] - passo * k) / 4)
                als.append(p * a1)
                dys.append(30 * (1 - p) + up)
        desenhar(atras, g["t"], g["_path"], g["_size"], 540, g["_base"], g["_track"], als, dys, blur_v=max(bv, bs))


def quadro(i):
    if i < CORTE:
        img = (Image.open(f"{Q}/q{i:03d}.png").convert("RGB") if MESA else
               camera(Image.open(f"{Q}/q{i:03d}.png").convert("RGB"), 1.35, 720)).convert("RGBA")
        b = blocos[0]
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        desenhar_topo(sh, b, i, L1_REAL + 6)
        sh = Image.fromarray((np.asarray(sh) * np.array([0, 0, 0, 0.45])).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
        img.alpha_composite(sh)
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        desenhar_topo(fr, b, i, L1_REAL)
        img.alpha_composite(fr)
        return img.convert("RGB")

    s = s_preto(i)
    foto = camera_preto(Image.open(f"{Q}/q{i:03d}.png").convert("RGB"), s)
    m = camera_preto(mascara_preto(i), s).filter(ImageFilter.GaussianBlur(1.2))
    base = FUNDO.copy()
    atras = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    frente = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    k = bloco_ativo(i)
    if k > 0:   # bloco anterior saindo
        sai = ease((i - blocos[k]["f"]) / 4)
        if sai < 1:
            desenhar_bloco(blocos[k - 1], i, frente, atras, L1, sai)
    desenhar_bloco(blocos[k], i, frente, atras, L1, 0)
    base.alpha_composite(atras)
    pessoa = foto.convert("RGBA")
    pessoa.putalpha(m)
    base.alpha_composite(pessoa)
    base.alpha_composite(frente)
    out = base.convert("RGB")
    if i >= N - 2:
        out = ImageOps.invert(out)
    return out


os.makedirs(C, exist_ok=True)
so = int(sys.argv[3]) if len(sys.argv) > 3 else None
for i in ([so] if so is not None else range(N)):
    quadro(i).save(f"{C}/c{i:03d}.png")
print("compor ok")
