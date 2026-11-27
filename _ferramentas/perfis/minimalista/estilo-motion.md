# Estilo de motion — minimalista

Origem: refs 02–05 analisadas em 19/11/2026 (`analises/sintese.md`, tiras quadro a quadro `analises/det_*.jpg`). Tendência, não regra. Numeração igual à do ofício de motion.

## §0 Densidade
- **BAIXA.** Num vídeo de 30–60 s: **uma tela branca só** (duas, no máximo, num vídeo acima de 50 s), de 10–18 s, no trecho em que a fala **lista ou explica etapas** (refs 02–05: começa em 15–19 s e vai até 26–37 s).
- Fora da tela branca: **nada de motion**, só a legenda.
- Gancho (0–3 s): **hook forte** (aprovado por Johann em 26/11, ref 06 `analises/hook_ref_06.md`, protótipo `videos/2026-11-24_4x4-hook1/Renders/..._TESTE-hook-forte_v02.mp4`). Substitui o antigo "sem animação, palavra azul pequena no topo", que Johann achou fraco:
  1. 1ª palavra (~0–0,4 s): fundo real, plano fechado 1,35×, a palavra já **gigante** no topo (Helvetica Neue Bold caixa alta, ~960 px de largura), entrando letra por letra (1 letra por quadro, fade de 3 quadros), sombra preta leve.
  2. Na 2ª palavra: **corte seco** para o **fundo preto quadriculado** (#060606, grade branca 11% de 72 px sumindo nas bordas, vinheta, **luz azul #0150F0 suave do alto**; não usar azul chapado, Johann recusou) com **Johann recortado** (rembg `u2net_human_seg`; o `birefnet-portrait` leva ~35 s/quadro, só para a versão final se precisar), câmera ~1,30× com o tronco saindo pela borda de baixo.
  3. Título em 2 linhas: linha de cima Helvetica Bold caixa alta (~165 px); embaixo a palavra/número **gigante atrás da cabeça** (o topo da cabeça cobre a base das letras). Número: dígitos sobem um a um (2 quadros de intervalo, 4 de subida, desfoque vertical); vale trocar um dígito no meio (2026 → 2027).
  4. Troca de frase: o bloco sobe e sai com desfoque em 4 quadros; o novo entra de baixo. A palavra-payoff em **Playfair SemiBold Italic branca**, gigante, atrás da cabeça, letra por letra (2 quadros de intervalo).
  5. Detalhe pequeno opcional: rótulo informativo em Helvetica 30 px espaçado, digitando (ex.: "RECESSO FORENSE · 20/12 A 20/01").
  6. Fim do hook: flash de negativo de 2 quadros e volta ao fundo real.
  - Sem legenda pequena durante o fundo preto (o título já mostra a fala). Som: whoosh na troca para o preto, pop no dígito que troca, whoosh leve na troca de frase.
- Fechamento: CTA falado ("aqui embaixo") com o apresentador e a legenda, sem peça de interface (refs 03–05).

## §1 Velocidade
- Palavra na tela branca: **troca seca**, sem animação. Cada palavra aparece no começo da fala dela e fica até a próxima (ref 03, 18–19 s).
- Card: sobe de baixo até o lugar em **3 quadros** (~0,10 s a 30 fps; Johann pediu mais rápido, 19/11), com desfoque de movimento vertical forte no caminho (ref 03, 26–27 s). Sem pausa no meio.
- Cards que já estão na tela não se mexem quando chega um novo: a pilha cresce para baixo.

## §2 Curvas
- Card: `expo.out` (chega muito rápido e assenta seco), **sem overshoot**. Desfoque de movimento: `filter: blur()` de ~12 px no começo, zerando no último quadro.
- Palavra: sem curva (`tl.set`).

## §4 Troca de cena (dois palcos)
1. **Apresentador** em tela cheia, só com a legenda. Alterna **plano fechado** (bloco do gancho) e **plano aberto**, trocando só nas viradas de bloco (ver `estilo-camera.md`).
2. **Tela branca** opaca (cobre a câmera; a voz continua), em duas fases:
   - **fase palavra:** uma palavra azul-marinho por vez, no centro (50% da altura), Creato Bold ~72 px;
   - **fase lista:** quando a fala começa a nomear etapas, os cards entram um por um, cada um na palavra que dá nome a ele, numa coluna centralizada, ~44 px de vão. Card **grande e "gordinho"** (Johann pediu maior em três rodadas, 19/11): **920 px de largura**, altura automática até **240 px** (168 px na pilha de 6), mesmo passando um pouco da área segura; ícone e letras no mínimo 1,3× os do `base.css`. A palavra falada continua aparecendo **embaixo da pilha**, em **80 px** (2× o `base.css`). Esses valores já são o padrão do `motion_branca.py`.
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
- Legenda (Johann, 19/11): **uma palavra por tela**, **Helvetica Neue Bold**, branca, minúsculas (siglas em maiúsculo), -0.035em, ~64 px, no peito (y≈940), sombra `0 4px 15px rgba(0,0,0,0.6)`. Entra no quadro da primeira sílaba com **pop de escala** (0 → ~1,15 em 3–4 quadros, assenta em 1 até o quadro 7–8), sem fade; depois fica parada e sai seca quando entra a próxima. Configuração em `pecas/legenda.json`; blocos com `legendas_blocos.py --max_palavras 1`.
- Sem palavra-chave em serifada e sem brilho colorido: só uma sombra preta suave para dar leitura.
- Na tela branca, a legenda **some** (a tela já mostra a palavra).
