#!/usr/bin/env bash
# monta as 30 combinações de lista_30.txt (3 em paralelo) e copia para a subpasta de entrega
R="C:/Users/deuse/OneDrive/Documentos/edicao-video-ytb"; cd "$R"; export PYTHONIOENCODING=utf-8
PY=_ferramentas/.venv/Scripts/python.exe; D="entrega videos/24-11 LEVA RECESSO/24-11 entrega videos combinados"; mkdir -p "$D"
cat videos/2026-11-24_4x4-combinacoes/lista_30.txt | tr -d '\r' | xargs -P 3 -L 1 sh -c 'f="videos/2026-11-24_4x4-combinacoes/Renders/H$0-B$1-C$2_v01.mp4"; [ -e "$f" ] || '"$PY"' _ferramentas/scripts/combinar_4x4.py $0 $1 $2 2>&1 | tail -1'
for f in videos/2026-11-24_4x4-combinacoes/Renders/H*_v01.mp4; do n=$(basename "$f"); grep -q "^$(echo $n | sed 's/H\([0-9]\)-B\([0-9]\)-C\([0-9]\)_v01.mp4/\1 \2 \3/')$" <(tr -d '\r' < videos/2026-11-24_4x4-combinacoes/lista_30.txt) && { [ -e "$D/$n" ] || cp "$f" "$D/$n"; }; done
ls "$D" | wc -l
