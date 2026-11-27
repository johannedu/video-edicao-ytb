---
name: edit-motion
description: "Constrói no HyperFrames as animações aprovadas no mapa, no estilo do perfil do vídeo (padrao, minimalista…): peças sobre o apresentador, tela dividida, telas de destaque com tipografia, texto sobre o apresentador desfocado, CTA, e anota os eventos para o som. Use em /edit-motion, após a edit-assets (ou a edit-mapa)."
---

# edit-motion

Constrói e renderiza cada animação aprovada no mapa. É a etapa mais longa e a que mais depende do ofício. O vídeo de revisão das animações sai junto com as legendas (`/edit-legendas`); aqui Johann confere por quadros-chave.

- **Lê:** estado (`motions` aprovados, `cortes`, `assets`), `fala_sequencia.txt`, perfil (`identidade.md`, `estilo-motion.md`, `catalogo.md`, peças-base em `pecas\`, se houver), `Assets\`.
- **Escreve:** um projeto HyperFrames por item em `_CLAUDE\motion\moNN\`; renders em `_CLAUDE\motion\renders\moNN_vNN.(mp4|mov)`; `eventos.json` por item; bloco `motions` atualizado (arquivo, versão, palco, saída, eventos).
- **Próximo passo:** `/edit-legendas`

Se `mapa` não estiver `concluido` (e `assets` `concluido` ou `nao_precisa`), pare e sugira terminar.

## Regras comuns
Antes de começar, leia `~/.claude/skills/edit/regras-comuns.md` (uma vez por sessão). Leia `oficio-motion.md` e `hyperframes.md` (nesta pasta) antes de construir. Para comandos e opções da versão em uso, use as skills `hyperframes` e `hyperframes-cli`. **Quando o perfil disser outra coisa, vale o perfil.**

## Perfil
O perfil é o do campo `perfil` do `projeto.json` (`_ferramentas\perfis\<perfil>\`). Leia dele, antes de construir:
- `identidade.md`: cores, fontes (carregar com `@font-face` a partir de `C:\Users\deuse\OneDrive\Documentos\edicao-video-ytb\fontes\`, copiando os arquivos usados para a pasta do projeto HyperFrames), material, logo, o que nunca usar.
- `estilo-motion.md`: velocidades, curvas, palcos permitidos, densidade.
- Exemplo (`padrao`): #0150F0 (azul da marca desde 24/11; era #245FDE), Creato Display + Apple Garamond Italic, entradas secas de 5–10 frames, três palcos. **Não use esses valores em outro perfil.**

## Formatos por palco (o `montar.py` compõe)
| Palco | Render | Como entra no vídeo |
|---|---|---|
| 1 · apresentador + peça | sobreposição com transparência (MOV ProRes 4444 ou o formato com alfa que o HyperFrames entregar e o FFmpeg ler) | por cima da câmera |
| 2 · tela dividida | quadro 1080×1920 com o painel em cima e a metade de baixo **transparente** | a câmera ocupa a metade de baixo (layout `dividida` no estado; a etapa de câmera enquadra o rosto ali) |
| 3 · tela cheia de destaque | MP4 opaco | cobre a câmera; a voz continua |
| ênfase com desfoque | sobreposição com o texto; o desfoque da câmera é feito pelo `montar.py` (flag `desfocar_camera` no item) | por cima da câmera desfocada |

- Compor e renderizar em 1080×1920, 30 fps. Duração da raiz = `(N − 0,5) / 30`, N = frames do item na sequência.
- Texto ≥ 28 px e dentro da área segura; nada sobre o rosto (palco 1: peças abaixo da legenda, ~65–80% da altura).
- **Tempo de leitura de nome/logo:** o que entra numa palavra fica ≥ 0,8 s na tela antes de sair; se o corte vem logo depois, estica o item até o corte seguinte (no 1º vídeo a Meta sumia em 0,2 s).
- **Saída marcada com a direção** ("para cima", "lateral esquerda"): a câmera usa isso.
- **Eventos para o som** em `eventos.json` (tempo, tipo em palavras livres, força, duração, descrição) — ver `hyperframes.md`.
- **Asset faltando:** marcador visível "ASSET FALTANDO: …" no lugar, no mesmo tamanho e tempo.

## Ciclo por item
1. Ler o item (conceito, storyboard, palco, texto, gatilhos, intenção de câmera). Tempo 0 = início do item na sequência; cada gatilho em `tempo_da_palavra − início`.
2. Construir (versão do HyperFrames fixa no estado do vídeo: a mais nova no primeiro item do vídeo).
3. `check` → corrigir; `snapshot` em entrada, ápice e saída → **olhar** (legível, alinhado, nada encoberto, transparência certa).
4. Render em fila, em segundo plano, versão no nome.
5. Conferir o arquivo: resolução, 30 fps, número de frames = duração do item, alfa nas sobreposições, a última letra de palavra com gradiente.
6. Registrar no estado (script recusa o que não bater).

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `motion_registrar.py` | confere e registra cada render (frames, fps, resolução, alfa) e os eventos | recusar frames a mais/a menos |
| `motion_folha.py` | folha de quadros-chave de todos os itens sobre o quadro real da câmera (para Johann conferir no chat) | extrair o quadro do MOV para PNG antes de compor (compor direto do MOV com `-ss` saiu vazio) |
| `montar.py` (estende) | passa a sobrepor os renders de motion no tempo de cada item, com os layouts de palco | sobreposição com alfa; layout `dividida`; desfoque da câmera só durante o item |

Na primeira vez, escreva os que faltam, teste e anote o uso aqui.
- **Uso (testado em 18/11, vídeo teste-naodependa, HyperFrames 0.9.69):** `$env:PYTHONIOENCODING="utf-8"`.
  - **Um projeto só por vídeo** (não um por item): `_CLAUDE\motion\hf\`, criado com `npx --yes hyperframes@<versão> init hf --skip-skills --skill=hyperframes`; fontes usadas copiadas para `hf\assets\fonts\`, assets para `hf\assets\img\`. Renderiza **uma camada transparente única** (`render --format mov --quality looks -o ..\renders\motion_vNN.mov` → ProRes 4444 com alfa; 54 s levaram ~3m40s e ~630 MB). Telas cheias são opacas dentro dela.
  - Cada item tem uma fonte em `hf\src\<id>.html` com blocos `<style>`, `<markup>`, `<script>` (a variável `tl` e a duração `D` já existem; ids prefixados com o id do item). `python _ferramentas\scripts\motion_hf_build.py <pasta>` gera `compositions\<id>.html` (injeta `perfis\<perfil>\pecas\base.css` do perfil do vídeo — no `padrao`: fontes, cores, cards, fundos azul/off-white, `.lq-w` para palavra que acende) e o `index.html` (hosts no tempo da sequência; o último item ganha `segurar_fim`).
  - `npx --yes hyperframes@<versão> check --json > ..\check.log` (a saída é longa: ler o JSON do log) e `snapshot --at t1,t2,…` (tempos da **sequência**). Avisos aceitos: `subcomposition_blanks_before_host` (é camada) e `film_silent` (o som vem depois).
  - `python motion_registrar.py <pasta> _CLAUDE/motion/renders/motion_vNN.mov` (confere 1080×1920, 30 fps, alfa, frames, canto transparente no palco 1) → `motions.render`.
  - `python montar.py <pasta> motion --sem_marcadores` compõe sobre a câmera (tela dividida recorta 1080×960 a partir de `camera.dividida_y`, padrão 200; desfoque com fade nas ênfases); `python motion_folha.py <pasta> <video composto>` → `_CLAUDE\motion\folha_vNN.jpg`.
  - Eventos para o som: `_CLAUDE\motion\eventos.json` (item, tempo na sequência, tipo, força, descrição).
- **Conferência de bordas (obrigatória antes de mostrar):** `python conferir_bordas.py <pasta> <video composto> [--palcos 2,enfase]` → tiras quadro a quadro de ±0,3 s em volta de cada entrada e saída, em `_CLAUDE\motion\bordas\`. Olhar todas. A folha de quadros-chave não pega erro de borda.
- **Hook forte do minimalista (palco `hook_forte`, 26/11):** não usa HyperFrames. `_ferramentas\scripts\hook_forte.py` (com o `.venv`): `mascara` → (`remascara`, se o hook tem objeto na mão) → `compor` → `montar <render_base> <saída>`. Config em `_CLAUDE\motion\hook_forte\hook_forte.json` (blocos do título, `corte`, `volta`; `mesa`/`modelo`/`remendos` para manter livro e mesa). Revisão: montar sobre o corte em resolução cheia; no final, aplicar o `montar` sobre o render final. Opções no cabeçalho do script.
- **Tela dividida (regra firme):** o fundo do painel cobre a metade de cima **o item inteiro, parado**; só o conteúdo desce/sobe. Se o painel deslizar, a câmera cheia aparece atrás e o rosto fica duplicado (Johann pegou em 18/11). Começo e fim do item caem num corte.
- **`fromTo` com opacidade > 0 no "from"** sem `immediateRender: false` aparece desde o tempo 0 da cena (o anel do mo07 ficou visível o tempo todo): todo tween que não é o primeiro do elemento leva `immediateRender: false`, e o estado escondido vem do CSS.
- **Armadilhas vistas:** área segura do Reels/TikTok (texto fora dos 168 px de cima e acima de ~1330 px; o `check` avisa); `tl.set` de esconder no tempo 0 não vale — esconder pelo CSS; notificações empilhadas sobrepostas acusam erro de layout (deixar as de trás sem texto); texto < 28 px é aviso.

## Resumo no chat
O que foi construído, o que não deu para fazer como no storyboard (e por quê), assets faltando, e a folha de quadros-chave. Marque `aguardando_aprovacao`.

## Revisão
- Por número: "mo04 mais lento", "mo07 tira". Ajustar só os citados, nova versão.
- **Feedback de qualidade geral** ("básico", "amador", "sem vida") pede **refazer**, não retocar: reler as referências do perfil do vídeo (`perfis\<perfil>\analises\`), dizer numa frase a nova direção e construir de novo.
- Mudou a duração de um item: mudar no plano e registrar de novo.
- Anotar aprendizados no caderno.

## Aprovação
Marque `concluido`. Olhe o que deu certo: um padrão que se repetiu vira item do `catalogo.md`; um elemento que ficou bom vira peça-base em `perfis\<perfil>\pecas\` (do perfil do vídeo) (propor a Johann, gravar com o "sim"). Diga quantos aprendizados ficaram anotados e sugira `/clear` e `/edit`.

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto.
- Nunca usar `publish`/`share` do HyperFrames.
- Falar com Johann em português, de forma curta.
