# Estilo de câmera — minimalista

Origem: refs 02–05 analisadas em 19/11/2026 (`analises/sintese.md`). Tendência, não regra.

- **Câmera sempre viva, sem punch.** Zoom lento e contínuo enquanto fala, centrado no rosto: em cada take aproxima ou afasta, alternando a cada corte (~2,5%/s, no máximo 8%). Nada que aproxime muito. Sem aproximação por baixo e sem câmera casada com animação. (Aprovado por Johann no lote 23/11, vídeos 4620–4628; antes era câmera parada, como nas 4 refs.)
- **Dois planos, trocando por bloco, não a cada corte:**
  1. **fechado** do começo até o fim do gancho ou da primeira ideia (~7–10 s nas refs);
  2. **aberto** (1,0×) até a tela branca;
  3. depois da tela branca, **aberto**; pode voltar ao fechado uma vez no CTA (ref 02).
- **Escala do fechado:** nas refs (gravadas em 4K) o rosto fica ~1,7× maior. Com o bruto do iPhone, usar o máximo que não deixe a imagem mole: **1,35×**, rosto centrado, olhos a 35% da altura (aprovado por Johann nos vídeos 3874, 3875 e 3876, 19/11).
- **Cortes dentro do bloco:** ficam no mesmo plano (corte seco, sem alternar). É isso que dá o ar mais calmo.
- **Flash de negativo** (ver `estilo-motion.md` §5): os 2 últimos quadros antes da troca fechado → aberto; na saída da tela branca, o último quadro dela e o primeiro do vídeo.

## Como aplicar (scripts, 19/11)
- `movimentos.json` deste perfil: `{"aberto": 1.0, "fechado": 1.35, "push": 0, "olhos_y": 0.35, "split_escala": 1.15, "split_alvo_y": 680, "deriva": {"vel": 0.025, "max": 0.08}, "planos": [{"de": 0, "plano": "fechado"}, {"de": <fim do bloco 1>, "plano": "aberto"}, ...], "movs": []}`. Com `planos`, o `camera_calc.py` troca de plano só nesses tempos (escolher tempos de corte) e não avisa "corte sem mudança de plano".
- Flashes: `estado.py <pasta> --set camera.flashes '[[t0, t1], ...]'` (segundos da sequência; 2 quadros = 2/30 s). O `montar.py` inverte o quadro final nesses trechos.
