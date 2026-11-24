#!/usr/bin/env bash
# Uso: bash motion_texto_volta_render.sh <pasta do vídeo> <NN>  — gera, renderiza atrás/frente, compõe com o recorte, registra e monta a revisão
set -e
R="$(cd "$(dirname "$0")/../.." && pwd)"; V="$1"; N="$2"; PY="$R/_ferramentas/.venv/Scripts/python.exe"; export PYTHONIOENCODING=utf-8
"$PY" "$R/_ferramentas/scripts/motion_texto_volta.py" "$V"
M="$V/_CLAUDE/motion"; mkdir -p "$M/renders"
for c in atras frente; do (cd "$M" && npx --yes hyperframes@0.9.85 render hf_$c --format mov --quality looks -o renders/${c}_v$N.mov --quiet > render_$c.log 2>&1); done
"$PY" "$R/_ferramentas/scripts/motion_compor_recorte.py" "$V" "$N"
"$PY" "$R/_ferramentas/scripts/motion_registrar.py" "$V" "_CLAUDE/motion/renders/motion_v$N.mov" | tail -1
"$PY" "$R/_ferramentas/scripts/montar.py" "$V" motion --sem_marcadores | tail -1
