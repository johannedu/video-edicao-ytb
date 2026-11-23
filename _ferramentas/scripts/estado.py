"""Lê e muda o estado do vídeo (_CLAUDE/projeto.json) sem abrir o arquivo inteiro.

Uso:
  estado.py <pasta> --criar --projeto 2026-11-18_Nome [--perfil padrao]
  estado.py <pasta> status
  estado.py <pasta> <bloco> [--json]          resumo de um bloco (ex.: cortes, motions) / bloco inteiro
  estado.py <pasta> --item <id>                um item por id (s001, mo03, cam05, sfx07, p01, m002, a01)
  estado.py <pasta> --set <caminho> <valor>    caminho com pontos (ex.: midia.fps 30); valor em JSON ou texto
  estado.py <pasta> --etapa <etapa>=<status>   ao marcar concluido, guarda a assinatura do que a etapa leu
  estado.py <pasta> --pendencia <etapa> "<texto>"
  estado.py <pasta> --resolver <id>

<pasta> é a pasta do vídeo (a que tem _CLAUDE/). Escrita atômica, com cópia do anterior em _CLAUDE/projeto.json.bak.
Alertas: se um bloco que uma etapa concluída leu mudou depois, o status avisa o que refazer.
"""
import sys, os, json, hashlib, argparse, re, tempfile, shutil, datetime

ETAPAS = ["iniciar", "preparar", "cortes", "mapa", "assets", "motion", "legendas", "camera", "som"]
STATUS = ["pendente", "em_andamento", "aguardando_aprovacao", "aguardando_pessoa", "concluido", "nao_precisa"]
# o que cada etapa lê de etapas anteriores (para os alertas de "mudou depois")
DEPENDE = {
    "cortes": ["transcricao"],
    "mapa": ["cortes"],
    "motion": ["cortes", "motions.plano"],
    "legendas": ["cortes", "motions.itens"],
    "camera": ["cortes", "motions.itens"],
    "som": ["cortes", "motions.itens", "camera"],
}


def caminho(pasta):
    return os.path.join(pasta, "_CLAUDE", "projeto.json")


def ler(pasta):
    with open(caminho(pasta), encoding="utf-8") as f:
        return json.load(f)


def gravar(pasta, d):
    p = caminho(pasta)
    if os.path.exists(p):
        shutil.copy2(p, p + ".bak")
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(p), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    os.replace(tmp, p)


def pegar(d, cam):
    for k in cam.split("."):
        if isinstance(d, dict) and k in d:
            d = d[k]
        elif isinstance(d, list) and k.isdigit() and int(k) < len(d):
            d = d[int(k)]
        else:
            return None
    return d


def assinatura(d, cam):
    v = pegar(d, cam)
    return hashlib.sha1(json.dumps(v, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def achar_item(d, iid):
    if isinstance(d, dict):
        if d.get("id") == iid:
            return d
        for v in d.values():
            r = achar_item(v, iid)
            if r is not None:
                return r
    elif isinstance(d, list):
        for v in d:
            r = achar_item(v, iid)
            if r is not None:
                return r
    return None


def alertas(d):
    out = []
    for et, deps in DEPENDE.items():
        if d["etapas"].get(et) != "concluido":
            continue
        ass = d.get("assinaturas", {}).get(et, {})
        for cam in deps:
            if cam in ass and ass[cam] != assinatura(d, cam):
                out.append(f"'{cam}' mudou depois que '{et}' foi aprovada: revisar {et}")
    return out


def aprendizados(pasta):
    p = os.path.join(pasta, "_CLAUDE", "aprendizados.md")
    if not os.path.exists(p):
        return 0, 0
    linhas = open(p, encoding="utf-8").read().splitlines()
    return sum(l.startswith("- [ ]") for l in linhas), len([l for l in linhas if l.startswith("- [")])


def resumo_bloco(nome, v):
    if isinstance(v, list):
        linhas = [f"{nome}: {len(v)} itens"]
        for it in v[:60]:
            if isinstance(it, dict):
                extra = {k: it[k] for k in ("status", "inicio", "fim", "tempo", "etapa") if k in it}
                txt = it.get("texto") or it.get("ideia") or it.get("descricao") or ""
                linhas.append(f"  {it.get('id', '?')} {json.dumps(extra, ensure_ascii=False)} {str(txt)[:70]}")
        if len(v) > 60:
            linhas.append(f"  … mais {len(v) - 60}")
        return "\n".join(linhas)
    if isinstance(v, dict):
        linhas = [f"{nome}:"]
        for k, x in v.items():
            if isinstance(x, (list, dict)):
                n = len(x)
                linhas.append(f"  {k}: [{n} {'itens' if isinstance(x, list) else 'campos'}]")
            else:
                linhas.append(f"  {k}: {str(x)[:90]}")
        return "\n".join(linhas)
    return f"{nome}: {v}"


def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("pasta")
    ap.add_argument("bloco", nargs="?")
    ap.add_argument("--criar", action="store_true")
    ap.add_argument("--projeto")
    ap.add_argument("--perfil", default="padrao")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--item")
    ap.add_argument("--set", nargs=2, metavar=("CAMINHO", "VALOR"))
    ap.add_argument("--etapa")
    ap.add_argument("--pendencia", nargs=2, metavar=("ETAPA", "TEXTO"))
    ap.add_argument("--resolver")
    ap.add_argument("-h", "--help", action="store_true")
    a = ap.parse_args()
    if a.help:
        print(__doc__)
        return
    pasta = a.pasta

    if a.criar:
        if os.path.exists(caminho(pasta)):
            sys.exit("ERRO: projeto.json já existe; nada foi sobrescrito.")
        os.makedirs(os.path.join(pasta, "_CLAUDE"), exist_ok=True)
        d = {"projeto": a.projeto or os.path.basename(os.path.abspath(pasta)), "perfil": a.perfil,
             "criado_em": datetime.date.today().isoformat(), "ferramentas": {},
             "etapas": {e: "pendente" for e in ETAPAS}, "pendencias": [], "assinaturas": {}}
        d["etapas"]["iniciar"] = "em_andamento"
        gravar(pasta, d)
        print(f"criado: {caminho(pasta)}")
        return

    d = ler(pasta)
    mudou = False

    if a.set:
        cam, val = a.set
        try:
            val = json.loads(val)
        except json.JSONDecodeError:
            pass
        alvo = d
        ks = cam.split(".")
        for k in ks[:-1]:
            alvo = alvo[int(k)] if isinstance(alvo, list) else alvo.setdefault(k, {})
        if isinstance(alvo, list):
            alvo[int(ks[-1])] = val
        else:
            alvo[ks[-1]] = val
        mudou = True
        print(f"{cam} = {json.dumps(val, ensure_ascii=False)[:120]}")

    if a.etapa:
        et, st = a.etapa.split("=")
        if et not in ETAPAS or st not in STATUS:
            sys.exit(f"ERRO: etapa em {ETAPAS}, status em {STATUS}")
        d["etapas"][et] = st
        if st == "concluido" and et in DEPENDE:
            d.setdefault("assinaturas", {})[et] = {c: assinatura(d, c) for c in DEPENDE[et]}
        mudou = True
        print(f"{et} = {st}")

    if a.pendencia:
        et, txt = a.pendencia
        n = max([int(p["id"][1:]) for p in d["pendencias"]] + [0]) + 1
        p = {"id": f"p{n:02d}", "etapa": et, "texto": txt, "aberta": True,
             "criada": datetime.datetime.now().isoformat(timespec="minutes")}
        d["pendencias"].append(p)
        mudou = True
        print(f"pendência {p['id']} ({et}): {txt}")

    if a.resolver:
        for p in d["pendencias"]:
            if p["id"] == a.resolver:
                p["aberta"] = False
                mudou = True
                print(f"{a.resolver} resolvida")
                break
        else:
            sys.exit(f"ERRO: pendência {a.resolver} não existe")

    if mudou:
        gravar(pasta, d)
        return

    if a.item:
        it = achar_item(d, a.item)
        print(json.dumps(it, ensure_ascii=False, indent=2) if it is not None else f"{a.item}: não encontrado")
        return

    if a.bloco == "status" or a.bloco is None:
        print(f"Projeto {d['projeto']} · perfil {d['perfil']}")
        for e in ETAPAS:
            print(f"  {e:<9} {d['etapas'].get(e, 'pendente')}")
        ab = [p for p in d["pendencias"] if p.get("aberta")]
        print(f"Pendências abertas: {len(ab)}")
        for p in ab:
            print(f"  {p['id']} ({p['etapa']}) {p['texto']}")
        al = alertas(d)
        print(f"Alertas: {len(al)}")
        for x in al:
            print(f"  ! {x}")
        a_ab, a_tot = aprendizados(pasta)
        print(f"Aprendizados: {a_ab} a aplicar ({a_tot} no caderno)")
        return

    v = pegar(d, a.bloco)
    if v is None:
        sys.exit(f"bloco '{a.bloco}' não existe. Blocos: {', '.join(d.keys())}")
    print(json.dumps(v, ensure_ascii=False, indent=2) if a.json else resumo_bloco(a.bloco, v))


if __name__ == "__main__":
    main()
