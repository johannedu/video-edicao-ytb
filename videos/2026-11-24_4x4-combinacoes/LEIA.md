# Combinações da leva 4x4 (recesso forense, 24/11)

Não é um projeto de vídeo do fluxo `/edit`: aqui só se juntam as peças prontas da leva (`2026-11-24_4x4-hookN`, `-bodyN`, `-ctaN`).

- `lista_30.txt`: as combinações escolhidas (hook body cta), equilibradas entre as peças.
- `rodar_30.sh`: roda `_ferramentas/scripts/combinar_4x4.py` para cada linha da lista.
- `Renders/H{h}-B{b}-C{c}_vNN.mp4`: os vídeos montados (música única, sons de emenda, −14 LUFS). Ficam fora do Git.
- `nomes_entrega.txt`: o número de cada arquivo na entrega (`entrega videos/24-11 LEVA RECESSO/24-11 entrega videos combinados/1.mp4` = `H1-B1-C1_v01.mp4`, e assim por diante).
- Hooks com o hook forte (fundo preto, 26/11): `HOOK N_v02.mp4` na entrega; para combinar com eles, `combinar_4x4.py h b c --versao 02 --hook_v 02`. Em 26/11 Johann mandou parar essa recombinação: as combinações entregues continuam as v01.
