# Estilo de câmera — organico

Origem: pedido de Johann em 19/11/2026 ("edição dopaminérgica", punches nos cortes). Tendência, não regra; calibrar.

- **Alternância a cada corte:** aberto (1,0×) ↔ fechado (**1,25×**, olhos a 35% da altura). Todo corte troca de plano: é o que dá ritmo. Primeiro segmento abre **fechado** (gancho com o rosto grande).
- **Punch nas palavras de ápice:** só **2–3 por vídeo** (o estilo é minimalista na essência, Johann 19/11), nas batidas do mapa, +7% (`alvo` 1,07).
- **Aproximação lenta** por baixo (push ~2%) em cada take, quase imperceptível.
- **Sob a tela preta:** sem movimento (a câmera não aparece).
- **Flash de negativo** só nas entradas e saídas da tela preta (como no minimalista). Nas trocas de plano comuns, corte seco.
- Nunca mostrar a borda do quadro; o bruto é 4K, então o 1080 com 1,25× (até ~1,36× no punch) segue aceitável, como o 1,35× aprovado no minimalista.

## Como aplicar (scripts)
- `movimentos.json`: `{"aberto": 1.0, "fechado": 1.25, "push": 0.03, "olhos_y": 0.35, "comeca": "fechado", "movs": [punches]}`, sem `planos` (alternância automática do `camera_calc.py`).
- Flashes: `estado.py <pasta> --set camera.flashes '[[t0, t1], ...]'`.
