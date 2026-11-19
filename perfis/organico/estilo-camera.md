# Estilo de câmera — organico

Origem: pedido de Johann em 19/11/2026 ("edição dopaminérgica", punches nos cortes). Tendência, não regra; calibrar.

- **Alternância a cada corte:** aberto (1,0×) ↔ fechado (**1,30×**, olhos a 35% da altura). Todo corte troca de plano: é o que dá ritmo. Primeiro segmento abre **fechado** (gancho com o rosto grande).
- **Punch nas palavras-chave:** quando a legenda mostra uma palavra-chave dourada, punch seco na mesma palavra (+6–8%, 5 quadros, `power2.out`), assentando em ~0,3 s. Não em todas: ~metade, variando com a alternância.
- **Aproximação lenta** por baixo (push ~3%) em cada take, para nunca ficar parado.
- **Sob a tela preta:** sem movimento (a câmera não aparece).
- **Flash de negativo** só nas entradas e saídas da tela preta (como no minimalista). Nas trocas de plano comuns, corte seco.
- Nunca mostrar a borda do quadro; o bruto é 4K, então o 1,30× continua nítido.

## Como aplicar (scripts)
- `movimentos.json`: `{"aberto": 1.0, "fechado": 1.3, "push": 0.03, "olhos_y": 0.35, "comeca": "fechado", "movs": [punches]}`, sem `planos` (alternância automática do `camera_calc.py`).
- Flashes: `estado.py <pasta> --set camera.flashes '[[t0, t1], ...]'`.
