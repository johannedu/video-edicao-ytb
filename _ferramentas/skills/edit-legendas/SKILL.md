---
name: edit-legendas
description: "Cria as legendas palavra por palavra no estilo do perfil do vídeo (fontes, cor, tamanho e posição do perfil; no padrao, Creato Display branca com palavra-chave em Apple Garamond itálica), sincronizadas pela transcrição, escondidas ou deslocadas sob as telas de motion, e entrega o vídeo leve de revisão com motion + legendas. Use em /edit-legendas, após a edit-motion."
---

# edit-legendas

Legenda palavra por palavra, sincronizada com a fala, e o primeiro vídeo de revisão com as animações.

- **Lê:** estado (`cortes`, `motions` com a marcação de legenda por item), transcrição por palavra (no tempo da sequência), `Docs\briefing.md` ("termos", para grafia), perfil (`identidade.md`, `estilo-motion.md` §9).
- **Escreve:** `_CLAUDE\legendas\legendas.json` (blocos, palavras, palavra-chave), projeto HyperFrames `_CLAUDE\legendas\hf\`, render com alfa `_CLAUDE\legendas\legendas_vNN.mov`, bloco `legendas` no estado; `Renders\<projeto>_motion-legendas_vNN.mp4`.
- **Próximo passo:** `/edit-camera`

Se `motion` não estiver `concluido`, pare e sugira terminar.

## Regras comuns
Antes de começar, leia `~/.claude/skills/edit/regras-comuns.md` (uma vez por sessão). Armadilhas do HyperFrames: `~/.claude/skills/edit-motion/hyperframes.md`.

## Ofício
- **Legenda única (regra de todos os estilos, 24/11, pedido de Johann):** a do minimalista — Helvetica Neue Bold branca, minúscula, **uma palavra por tela** com pop, sem pontuação; hook (1ª frase) e oferta ("40% off") em Playfair SemiBold Italic azul **#0150F0** (`legendas_destaques.py`). Cada perfil só ajusta o `y` (padrao e organico-padrao em 1000, por causa da tela dividida) e, nos orgânicos, a palavra-chave dourada. O `legendas_blocos.py` já lê do perfil quantas palavras por tela. Os itens abaixo sobre blocos de 2–5 palavras, Creato e Garamond valiam até 23/11 e ficam para perfil que um dia pedir outra legenda.
- **Fonte azul, regra (Johann, 26/11):** texto azul (#0150F0) nunca leva sombra/brilho branco nem sombra escura pesada; só uma sombra leve em azul mais claro: `0 2px 10px rgba(110,160,255,0.35)` (já nos `legenda.json` de todos os perfis).
- **Blocos curtos:** 2–5 palavras por bloco (1–2 linhas), quebrando em fronteira de frase/ideia, nunca deixando artigo ou preposição sozinho no fim da linha.
- **Palavra por palavra:** cada palavra entra no tempo dela (transcrição); a linha se recentraliza a cada palavra (~0,5 s, `power3.out`) ou a linha inteira aparece apagada e cada palavra acende. Nunca revelar sem recentralizar.
- **Estilo da legenda vem do perfil do vídeo** (`identidade.md` e `estilo-motion.md` §9 de `perfis\<perfil>\`): fontes, cor, tamanho, posição, se tem palavra-chave e como ela aparece. Os números abaixo são do `padrao`.
- **Palavra-chave:** no máximo 1 por bloco (e nem todo bloco), na fonte de destaque do perfil (`padrao`: **Apple Garamond Italic**; o resto em **Creato Display** branca). Escolha pelo sentido (o substantivo ou número que carrega a ideia), não por regra fixa.
- **Posição:** meio-baixo (~60–65% da altura), pequena como nas referências, sem cobrir o rosto nem as peças do palco 1 (que ficam logo abaixo).
- **Sob o motion** (marcação do mapa por item): **some** nas telas cheias que já mostram o texto; **vai para a faixa do apresentador** na tela dividida; segue normal no palco 1.
- **Grafia:** corrigir pela lista de termos do briefing; manter o que foi falado (sem reescrever frase). Hesitações cortadas não aparecem.
- **Legibilidade:** branco com sombra suave para ler sobre qualquer fundo; ≥ 28 px em 1080p.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `legendas_blocos.py` | gera os blocos a partir das palavras no tempo da sequência e das marcações do mapa | palavra cortada pela borda de um segmento; tempos em frames (`tempo.py`) |
| `montar.py` (estende) | passa a sobrepor a legenda (alfa) | a legenda fica acima do motion do palco 1 e abaixo das telas cheias |

Na primeira vez, escreva os que faltam, teste e anote o uso aqui.
- **Uso (testado em 18/11, vídeo teste-naodependa):** `$env:PYTHONIOENCODING="utf-8"`;
  1. `python _ferramentas\scripts\legendas_blocos.py <pasta>` → `_CLAUDE\legendas\legendas.json` e a lista numerada (`l01 … 0:palavra 1:palavra`); blocos sob itens `some` são descartados; palavras fracas não ficam no fim do bloco; frase nova sem ponto na transcrição (maiúscula no meio) abre bloco novo e a última palavra da frase pode entrar como 5ª para não ficar sozinha (23/11; siglas, nomes da lista `PROPRIOS` e "Saiba Mais" não quebram — nome próprio novo entra na lista);
  2. o Claude grava as palavras-chave no campo `chave` (índice da palavra) de cada bloco — no máximo 1 por bloco, ~1 a cada 2 blocos; e corrige a grafia lendo o texto corrido (marca: a transcrição escreve "Lacla/Lakla/Lakela" → **Laquila**; aspas soltas saem; palavra repetida por gaguejo, como "E E", fica uma só);
  2b. **perfil com `estilos` no `legenda.json`** (todos desde 24/11; minimalista desde 23/11): `python legendas_destaques.py <pasta>` → "quarenta por cento" vira "40%", a 1ª frase ganha `"estilo": "hook"` e o "40%" + "off"/"de desconto" vira um bloco "40% off" com `"estilo": "oferta"` (pode rodar de novo). O build aplica de cada estilo: `y`, `tamanho`, `cor`, `caixa`, `sombra`, `espacamento`, `fonte`/`peso` (caminho dentro de `fontes\`, ex. `static/PlayfairDisplay-SemiBoldItalic.ttf`), `linhas` (uma linha por palavra com a escala de cada uma) e `entrada: "sobe"` (sobe 160 px em 0,4 s, sem pop). Atenção: `caixa` minúscula mantém palavra toda em maiúscula como sigla ("OFF"), por isso o script grava "off";
  3. `python legendas_hf_build.py <pasta> [--y …] [--tamanho …]` (fonte, peso, tamanho, y, sombra, opacidade da palavra apagada e fonte da palavra-chave vêm de `perfis\<perfil>\pecas\legenda.json`; sem o arquivo, valem os do `padrao`: Creato Bold 60 px, y 1040, brilho azul-escuro, Garamond na chave; `"fonte_chave": null` desliga a palavra-chave) → projeto `_CLAUDE\legendas\hf\` (uma composição, fundo transparente, duração do vídeo inteiro: cortes + `segurar_fim`, a mesma conta do `montar.py`; até 19/11 usava o fim do motion e cortava a legenda no minimalista, onde o motion acaba antes do vídeo);
  4. render: `npx --yes hyperframes@<versão> render --format mov --quality looks -o ..\legendas_vNN.mov` (~4 min para 54 s); registrar com `estado.py --set legendas '{"arquivo":…,"render":{"arquivo":"_CLAUDE/legendas/legendas_vNN.mov","versao":N}}'`;
  5. `python montar.py <pasta> motion-legendas` (a legenda entra por cima do motion).
- **Testar visual novo sem render:** `npx hyperframes@<versão> snapshot --at t1,t2 --no-end --keep -o <pasta>` no `hf\` da legenda e sobrepor o PNG (transparente) num quadro do último `Renders\..._motion_vNN.mp4` com ffmpeg (`overlay`). Mostrar a Johann antes de renderizar o lote: no 23/11 o visual mudou 6 vezes.
- **Visto no 1º vídeo:** fundo de janela clara apaga legenda branca com sombra preta fraca → brilho azul-escuro forte (`0 0 26px rgba(12,32,90,.8)`); palavra ainda não dita a 45% de opacidade. Na tela dividida, a legenda em y≈1040 fica logo abaixo do painel, acima da cabeça: serve para os dois modos.

## Passo a passo
1. Status e pendências.
2. `legendas_blocos.py`; o Claude revisa os blocos e escolhe as palavras-chave (lendo o texto, não palavra por palavra no arquivo inteiro).
3. Construir no HyperFrames (uma composição para o vídeo inteiro), `check`, `snapshot` de 3–4 blocos, render com alfa.
4. `montar.py` → `Renders\<projeto>_motion-legendas_vNN.mp4` (540×960, contador), em segundo plano.

## Resumo no chat
Quantos blocos, a lista das palavras-chave, onde a legenda some/desloca, e o caminho do vídeo de revisão (que mostra também as animações). Marque `aguardando_aprovacao`.

## Revisão
Johann assiste e pede por tempo ou número: legenda ("em 0:14 a palavra-chave é 'agenda'", "legenda maior") ou animação ("mo04 mais lento" → aplicar pela `/edit-motion`, nesta mesma conversa: abrir a skill e voltar). Agrupar pedidos, nova versão. Anotar aprendizados no caderno.

## Aprovação
Marque `concluido` (e confirme que `motion` segue `concluido`), diga quantos aprendizados ficaram anotados e sugira `/clear` e `/edit`.

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto.
- Falar com Johann em português, de forma curta.
