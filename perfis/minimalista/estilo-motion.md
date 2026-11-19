# Estilo de motion — minimalista

Origem: refs 02–05 analisadas em 19/11/2026 (`analises/sintese.md`, tiras quadro a quadro `analises/det_*.jpg`). Tendência, não regra. Numeração igual à do ofício de motion.

## §0 Densidade
- **BAIXA.** Num vídeo de 30–60 s: **uma tela branca só** (duas, no máximo, num vídeo acima de 50 s), de 10–18 s, no trecho em que a fala **lista ou explica etapas** (refs 02–05: começa em 15–19 s e vai até 26–37 s).
- Fora da tela branca: **nada de motion**, só a legenda.
- Gancho (0–3 s): **sem animação**. O plano fechado e a frase seguram sozinhos (as 4 refs). O som de abertura em ~0,8 s marca o começo.
- Fechamento: CTA falado ("aqui embaixo") com o apresentador e a legenda, sem peça de interface (refs 03–05).

## §1 Velocidade
- Palavra na tela branca: **troca seca**, sem animação. Cada palavra aparece no começo da fala dela e fica até a próxima (ref 03, 18–19 s).
- Card: sobe de baixo até o lugar em **3–4 quadros** (~0,13 s a 30 fps), com desfoque de movimento vertical forte no caminho (ref 03, 26–27 s). Sem pausa no meio.
- Cards que já estão na tela não se mexem quando chega um novo: a pilha cresce para baixo.

## §2 Curvas
- Card: `expo.out` (chega muito rápido e assenta seco), **sem overshoot**. Desfoque de movimento: `filter: blur()` de ~12 px no começo, zerando no último quadro.
- Palavra: sem curva (`tl.set`).

## §4 Troca de cena (dois palcos)
1. **Apresentador** em tela cheia, só com a legenda. Alterna **plano fechado** (bloco do gancho) e **plano aberto**, trocando só nas viradas de bloco (ver `estilo-camera.md`).
2. **Tela branca** opaca (cobre a câmera; a voz continua), em duas fases:
   - **fase palavra:** uma palavra azul-marinho por vez, no centro (50% da altura), Creato Bold ~72 px;
   - **fase lista:** quando a fala começa a nomear etapas, os cards entram um por um, cada um na palavra que dá nome a ele, numa coluna centralizada (~570 px de largura, ~44 px de vão). A palavra falada continua aparecendo **embaixo da pilha**, menor (~40 px).
- Sem tela dividida, sem ênfase com desfoque, sem peças sobre o apresentador.
- **Transição entre palcos e entre planos: flash de negativo** (§5). Nunca whoosh visual, zoom ou deslize.

## §5 Entradas e saídas
- **Flash de negativo (assinatura do estilo):**
  - plano fechado → aberto: os **2 últimos quadros** antes do corte com as cores invertidas, depois o corte seco;
  - vídeo → tela branca: **2 quadros pretos**, e o branco entra já com a primeira palavra;
  - tela branca → vídeo: **1 quadro** da tela branca invertida (fundo preto, cards claros) e **1 quadro** do vídeo invertido, depois o vídeo normal.
- Quem faz o quê: os **2 quadros pretos** ficam no começo da composição da tela branca (classe `.mn-preto`, peças-base). **Toda inversão de cores** (sobre o vídeo e sobre a tela branca) é feita pelo `montar.py`, que inverte o quadro final inteiro nos trechos de `camera.flashes` no estado (a etapa de câmera grava esses tempos). O HyperFrames não precisa desenhar nada invertido.
- A tela branca sai de uma vez (com o flash), com a pilha inteira. Os cards não saem um a um.

## §6 Texto vivo
- Palavra a palavra **literal**: a palavra na tela é a falada, sem resumo nem título. Palavras curtas ("o", "e") podem aparecer (as refs mostram).
- Card: título em caixa alta (o nome da etapa) e uma linha curta de descrição (o que ela faz), por exemplo "ENTREVISTA · levanta os fatos do caso".

## §9 Sobre o apresentador
- Legenda: **branca, Creato Display Medium, pequena (~46 px)**, 1–3 palavras por bloco, a **~50% da altura** (no peito, y≈960). A palavra ainda não dita aparece a ~45% e acende quando é dita (refs 02–05).
- Sem palavra-chave em serifada e sem brilho colorido: só uma sombra preta suave para dar leitura.
- Na tela branca, a legenda **some** (a tela já mostra a palavra).
