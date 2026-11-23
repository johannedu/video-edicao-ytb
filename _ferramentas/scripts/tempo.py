"""Tempo do fluxo: segundos <-> frames a 30 fps e timecode M:SS,d.

Uso na linha de comando:
  python tempo.py s2f 12.34      -> 370
  python tempo.py f2s 370        -> 12.3333
  python tempo.py tc 72.46       -> 1:12,5
  python tempo.py parse 1:12,5   -> 72.5
Em script: from tempo import s2f, f2s, tc, parse, FPS
"""
import sys

FPS = 30


def s2f(segundos: float) -> int:
    """Segundos -> frame (arredonda para o frame mais próximo). Única conta permitida no fluxo."""
    return int(round(float(segundos) * FPS))


def f2s(frame: int) -> float:
    return int(frame) / FPS


def tc(segundos: float) -> str:
    """Timecode M:SS,d (décimo de segundo), como o contador do vídeo de revisão."""
    d = int(round(float(segundos) * 10))
    m, resto = divmod(d, 600)
    s, dec = divmod(resto, 10)
    return f"{m}:{s:02d},{dec}"


def parse(texto: str) -> float:
    """Aceita '1:12,5', '1:12.5', '72,5', '72.5' ou '0:07'. Devolve segundos."""
    t = str(texto).strip().replace(",", ".")
    partes = t.split(":")
    seg = 0.0
    for p in partes:
        seg = seg * 60 + float(p)
    return seg


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    cmd, v = sys.argv[1], sys.argv[2]
    out = {"s2f": lambda: s2f(parse(v)), "f2s": lambda: round(f2s(int(v)), 4),
           "tc": lambda: tc(parse(v)), "parse": lambda: parse(v)}[cmd]()
    print(out)
