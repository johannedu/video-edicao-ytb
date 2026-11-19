"""Inventário de um bruto (ffprobe) com alertas.

Uso: python inventario.py <arquivo> [--json]
Alertas: sem áudio, taxa variável (VFR), fps diferente de 30, HDR (HLG/PQ/Dolby Vision), rotação no metadado.
"""
import sys, json, subprocess


def probe(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", f],
                         capture_output=True, text=True, encoding="utf-8")
    if out.returncode:
        raise SystemExit(f"ERRO: ffprobe não leu {f}: {out.stderr.strip()}")
    return json.loads(out.stdout)


def fr(x):
    try:
        n, d = x.split("/")
        return float(n) / float(d) if float(d) else 0.0
    except Exception:
        return 0.0


def inventario(f):
    p = probe(f)
    v = next((s for s in p["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in p["streams"] if s["codec_type"] == "audio"), None)
    if v is None:
        raise SystemExit("ERRO: arquivo sem vídeo")
    rot = 0
    for sd in v.get("side_data_list", []):
        if "rotation" in sd:
            rot = int(sd["rotation"])
    rot = rot or int(v.get("tags", {}).get("rotate", 0) or 0)
    info = {
        "arquivo": f,
        "duracao": float(p["format"]["duration"]),
        "largura": v["width"], "altura": v["height"], "rotacao": rot,
        "codec": v["codec_name"],
        "fps_r": round(fr(v.get("r_frame_rate", "0/1")), 3),
        "fps_media": round(fr(v.get("avg_frame_rate", "0/1")), 3),
        "transferencia": v.get("color_transfer"),
        "tem_audio": a is not None,
        "audio": {"codec": a["codec_name"], "taxa": int(a.get("sample_rate", 0)), "canais": a.get("channels")} if a else None,
        "data": p["format"].get("tags", {}).get("creation_time"),
    }
    al = []
    if not info["tem_audio"]:
        al.append("sem áudio")
    if abs(info["fps_r"] - info["fps_media"]) > 0.05:
        al.append(f"taxa variável (r={info['fps_r']} média={info['fps_media']})")
    if abs(info["fps_media"] - 30) > 0.05:
        al.append(f"fps {info['fps_media']} (entrega é 30)")
    if info["transferencia"] in ("arib-std-b67", "smpte2084") or any("DOVI" in json.dumps(sd) for sd in v.get("side_data_list", [])):
        al.append(f"HDR ({info['transferencia']}): converter para SDR")
    if rot:
        al.append(f"rotação {rot}° no metadado")
    info["alertas"] = al
    return info


if __name__ == "__main__":
    i = inventario(sys.argv[1])
    if "--json" in sys.argv:
        print(json.dumps(i, ensure_ascii=False, indent=2))
    else:
        print(f"{i['arquivo']}: {i['duracao']:.2f}s · {i['largura']}×{i['altura']} · rot {i['rotacao']} · {i['codec']} · "
              f"fps r={i['fps_r']} média={i['fps_media']} · {i['transferencia']} · áudio {i['audio']}")
        print("Alertas: " + ("; ".join(i["alertas"]) if i["alertas"] else "nenhum"))
