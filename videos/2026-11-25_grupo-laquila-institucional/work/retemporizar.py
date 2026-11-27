"""Adapta hf/index.html à narração nova: tempos por palavra novos (W1) e os tempos fixos
(cortes de cena, fundos) remapeados da fala antiga para a nova por interpolação entre palavras."""
import json, re, os, sys
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = [p["s"] for p in json.load(open(os.path.join(base, "work", "palavras_v01_antiga.json"), encoding="utf-8"))]
b = [p["s"] for p in json.load(open(os.path.join(base, "public", "palavras.json"), encoding="utf-8"))]
dur_nova = float(sys.argv[1])
T = round((int(-(-(dur_nova + 0.3 + 0.97) * 30 // 1)) - 0.5) / 30, 3)
p = os.path.join(base, "hf", "index.html")
s = open(p, encoding="utf-8").read()

# 1) arrays de tempo + função de remapeamento
i0 = s.index("  const W = [")
i1 = s.index("];", i0) + 2
novo = ("  const W0 = " + json.dumps(a) + ";   // fala antiga (onde os tempos fixos foram pensados)\n"
        "  const W = " + json.dumps(b) + ";    // fala nova\n"
        "  function M(t) {   // tempo de vídeo pensado na fala antiga → tempo na fala nova\n"
        "    const x = t - O; if (x <= W0[0]) return t + (W[0] - W0[0]);\n"
        "    for (let k = 1; k < W0.length; k++) if (x <= W0[k]) { const f = (x - W0[k-1]) / (W0[k] - W0[k-1]); return W[k-1] + f * (W[k] - W[k-1]) + O; }\n"
        "    return t + (W[W.length-1] - W0[W0.length-1]);\n  }")
s = s[:i0] + novo + s[i1:]
# 2) duração
s = s.replace('data-duration="47.483"', f'data-duration="{T}"').replace("const T = 47.483;", f"const T = {T};")
# 3) cenas e fundos passam pelo remapeamento
s = s.replace('if (n > 1) tl.set("#s" + n, { opacity: 1 }, ini);', 'if (n > 1) ini = M(ini); fim = (fim === T ? T : M(fim));\n    if (n > 1) tl.set("#s" + n, { opacity: 1 }, ini);')
s = s.replace("function fundo(n, t) {\n    if (n === bgAtual) return;", "function fundo(n, t) {\n    if (n === bgAtual) return; t = M(t);")
s = s.replace('sobe("#cel", 7.75, 520, 0.6);', 'sobe("#cel", M(7.75), 520, 0.6);')
s = s.replace('{ opacity: 1, duration: 0.3, ease: "none" }, 8.3);', '{ opacity: 1, duration: 0.3, ease: "none" }, M(8.3));')
s = s.replace('duration: 0.45, ease: "back.out(1.7)" }, 20.98);', 'duration: 0.45, ease: "back.out(1.7)" }, M(20.98));')
# 4) "pra" virou "para" na fala nova
s = s.replace('[["pra", 115], ["advogado.", 116]]', '[["para", 115], ["advogado.", 116]]')
# fundo() dentro da cena 5 já recebe tempo derivado de v(): não remapear de novo
s = s.replace('fundo("esc", tMarca - 0.05);', 'fundoV("esc", tMarca - 0.05);')
s = s.replace("  // marca: \"GRUPO\"", "  function fundoV(n, t) { if (n === bgAtual) return;\n    ft(BG[n], { opacity: 0 }, { opacity: 1, duration: 0.24, ease: \"power1.inOut\" }, t);\n    ft(BG[bgAtual], { opacity: 1 }, { opacity: 0, duration: 0.24, ease: \"power1.inOut\" }, t); bgAtual = n; }\n  // marca: \"GRUPO\"")
open(p, "w", encoding="utf-8").write(s)
print("ok T =", T)
