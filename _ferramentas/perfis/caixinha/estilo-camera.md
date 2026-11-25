# Estilo de câmera — caixinha

Origem: ref `Dfive8MR83X` analisada em 25/11/2026. Tendência, não regra.

- **Câmera parada dentro de cada plano** (a ref não tem zoom lento nem punch: o quadro fica idêntico por segundos).
- **Dois planos, trocando por bloco** (como o `minimalista`): aberto **1,0×** e fechado **~1,3×** (na ref o rosto fica ~1,3× maior no fechado), rosto centrado, olhos a 35%.
- **Toda troca de plano vai dentro de um flash branco** (`estilo-motion.md` §2): o corte de plano cai no pico do flash. Ref: aberto 0–10,3 s, fechado 10,3–24,4 s, aberto depois de 28,8 s.
- Na entrada de uma nova pergunta (caixinha com chicote), a câmera borra na horizontal (`"whip": true` no item do motion); pode trocar de plano no mesmo corte.
- Cortes dentro do bloco: no mesmo plano, corte seco.

## Como aplicar (scripts)
- `movimentos.json`: `{"aberto": 1.0, "fechado": 1.3, "push": 0, "olhos_y": 0.35, "split_escala": 1.15, "split_alvo_y": 680, "planos": [{"de": 0, "plano": "aberto"}, {"de": <tempo do flash>, "plano": "fechado"}, ...], "movs": []}` (sem `deriva`).
- Os tempos de troca em `planos` são os cortes que caem no pico de cada flash.
