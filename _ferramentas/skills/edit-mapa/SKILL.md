---
name: edit-mapa
description: "Planeja as animações do reel no estilo do perfil do vídeo (padrao, minimalista…): gancho, ênfases, tela dividida, telas de destaque, texto sobre o apresentador desfocado, CTA, e a intenção da câmera em volta delas, sem animar nada. Proposta numerada (mo01…) aprovada pelo chat. Use em /edit-mapa, após a edit-cortes."
---

# edit-mapa

A etapa que mais decide a qualidade do vídeo. Planeja onde entra animação, o que mostra, em que palco, e a intenção da câmera em volta. **Não anima nada**: propõe no chat, ajusta com Johann e grava o plano. Aqui mudar é barato; depois do render, um conceito fraco custa uma rodada inteira.

- **Lê:** estado (`cortes`, `transcricao`, `notas_edicao`), `Docs\briefing.md`, perfil (`identidade.md`, `estilo-motion.md`, `estilo-camera.md`, `catalogo.md`), `Assets\` (listar antes de pedir asset).
- **Escreve:** bloco `motions` (itens `mo01…`, com status) e `camera.intencoes` no estado; `_CLAUDE\mapa\fala_sequencia.txt`.
- **Próximo passo:** `/edit-assets` (ou `/edit-motion`, se nenhum asset faltar: marcar assets `nao_precisa`).

Se `cortes` não estiver `concluido`, pare e sugira terminá-la.

## Regras comuns
Antes de começar, leia `~/.claude/skills/edit/regras-comuns.md` (uma vez por sessão). Leia também `C:\Users\deuse\OneDrive\Documentos\edicao-video-ytb\guias\oficio-motion.md` (o ofício; quando o perfil disser outra coisa, vale o perfil).

## Ofício
- **O conteúdo decide a animação.** Para cada ideia, a forma visual que explica melhor *aquela* ideia. O catálogo do perfil é repertório, nunca obrigação. No gancho, um conceito próprio do assunto vale mais.
- **Uma coisa protagonista por vez.**
- **O perfil do vídeo manda** (campo `perfil` do `projeto.json`): densidade, palcos permitidos, cores e o que nunca usar vêm do `estilo-motion.md` e do `identidade.md` dele. Um palco que o perfil não lista não entra no mapa. Em qualquer perfil, cada item explica ou destaca algo real, não enfeita.
- **Exemplo do `padrao`** — densidade alta (algo muda a cada ~2–3 s) e **três palcos** (`estilo-motion.md` §4), alternando sem repetir o mesmo palco 3 vezes seguidas:
  1. **apresentador + peça:** Johann em tela cheia, peça de interface pequena sob a legenda, entrando na palavra;
  2. **tela dividida:** painel em cima (off-white ou azul) com a explicação animada, apresentador embaixo;
  3. **tela cheia de destaque:** azul texturizada ou off-white, tipografia escrita palavra a palavra + motion. A fala continua por baixo.
  - **Ênfase forte:** apresentador desfocado com a frase por cima (só nos 1–3 momentos de ápice).
- **Gancho (0–3 s):** planeje primeiro e com mais detalhe, quase palavra a palavra, com **storyboard** (conceito, camadas, câmera virtual, batidas, herói, vida, saída). Animação já no primeiro segundo.
- **Fechamento:** CTA do briefing com peça de interface (botão "Saiba Mais →", caixa de comentário, etc.) e logo no fim.
- **Duração e sincronia:** cada item dura o trecho da fala que ilustra (mín. ~1,5 s; telas de destaque 2–6 s). Texto segura ~1 s depois da última palavra, salvo corte ou outra animação. Cada entrada tem **palavra-gatilho** com tempo exato. Quando começa ou termina num corte, usar o **tempo exato do corte**, não o da palavra.
- **Legendas:** marque em cada item se a legenda **some** (telas cheias com o mesmo texto) ou **sobe/desce** (tela dividida: a legenda vai para a faixa do apresentador). A etapa de legendas lê isso.

## Câmera em volta (intenção em palavras)
Por item, quando houver o que dizer: **antes** ("acelera para dentro do rosto até o corte"), **durante** ("tela dividida: rosto centrado na metade de baixo"; "rosto sobe um pouco por causa do card embaixo"), **depois** ("chega de baixo, na direção da saída, e freia"). Batidas fora das animações: palavra, tempo e o quê ("punch seco em 'ninguém'"). Sob tela cheia a câmera não aparece: não planeje movimento ali.

## Assets
Liste `Assets\` antes. Peça só o que não dá para desenhar no código: logo de marca, print de site, foto, gravação de tela. Cada um com tipo e termo de busca (logo pelo nome da marca; ícone por palavra em inglês; print pela URL exata). Ícones simples, formas, diagramas, celulares, calendários, chips, gráficos: o render desenha.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `fala_sequencia.py` | transcrição no tempo da sequência: frase por linha, timecode, segmento, notas, e o **tempo exato de cada corte**; tempos de palavra de um trecho sob demanda | mesma conversão de frames de `tempo.py` |
| `mapa_gravar.py` | grava/atualiza os itens no estado preservando o status dos aprovados; avisa item que vaza frames num corte vizinho | ids estáveis |

Na primeira vez, escreva os que faltam, teste e anote o uso aqui.
- **Uso (testado em 18/11, vídeo teste-naodependa):** `$env:PYTHONIOENCODING="utf-8"`; scripts em `_ferramentas\scripts\`:
  1. `python fala_sequencia.py <pasta>` → `_CLAUDE\mapa\fala_sequencia.txt` (segmento, tempo de sequência, texto, `| corte X.XXXs`); `--palavras` dá `palavra@M:SS,d` (com `--de/--ate` para um trecho);
  2. o Claude escreve `_CLAUDE\mapa\plano.json` (`gancho_fim`, `tipo`, `fechamento_inicio`, `itens[{id,inicio,fim,palco(1|2|3|enfase),painel,legenda(normal|faixa_apresentador|some),ideia,gatilhos[{palavra,tempo}],storyboard,saida,camera{antes,durante,depois},assets,desfocar_camera}]`, `batidas_camera[]`, `assets[]`);
  3. `python mapa_gravar.py <pasta> [--aprovar mo01,mo02|todos]` → grava `motions`, `camera.intencoes`, `assets.itens`; avisa borda perto de corte, sobreposição, palco 3× seguido, gatilho fora do item.

## Passo a passo
1. Status e pendências.
2. `fala_sequencia.py`; ler inteiro.
3. Definir o fim do gancho, o tipo (anúncio/orgânico, do briefing) e o começo do fechamento; confirmar numa linha só se não vier do briefing.
4. Storyboard do gancho; plano do resto.
5. **Antes de mostrar, releia:** o conceito nasce desta fala ou serviria para qualquer vídeo? Os palcos alternam? Estou repetindo a mesma entrada/fórmula?
6. Mostrar o plano numerado e gravar.

## Resumo no chat
Uma linha por item: `mo01 · 0:00,0–0:02,8 · palco · ideia · gatilho · câmera`. O storyboard do gancho à parte, curto. Os assets que vão faltar. Marque `aguardando_aprovacao`.

## Revisão
Johann aprova, ajusta ou risca por número ("mo04 tira", "mo06 vira tela dividida"). Ao gravar de novo, preserve o status do que já foi aprovado. Anotar aprendizados no caderno.

## Aprovação
Marque `concluido`, diga quantos aprendizados ficaram anotados e sugira `/clear` e `/edit`.

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto.
- Falar com Johann em português, de forma curta.
