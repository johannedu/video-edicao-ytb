---
name: edit-assets
description: "Busca os arquivos reais que as animações precisam (logos, ícones, prints de site), mostra as opções numa folha numerada e lista o que Johann precisa mandar. Também funciona avulsa ('busca o logo do X'). Use em /edit-assets, após a edit-mapa."
---

# edit-assets

Busca os arquivos que as animações precisam e que não dá para desenhar em código. Pula sozinha se nada faltar (`nao_precisa`).

- **Lê:** estado (`motions`, lista de assets pedidos), `Assets\`, biblioteca fixa `_ferramentas\biblioteca\` (logos que voltam), perfil `identidade.md` (fundo para a folha de contato).
- **Escreve:** arquivos em `Assets\` (`a01_<nome>.svg`…), itens `a01…` no estado, `Assets\creditos.md` quando a licença pedir crédito.
- **Próximo passo:** `/edit-motion`

Se `mapa` não estiver `concluido`, pare e sugira terminá-la.

## Regras comuns
Antes de começar, leia `~/.claude/skills/edit/regras-comuns.md` (uma vez por sessão).

## O que é de quem
| Precisa de… | Quem resolve |
|---|---|
| Logo de marca ou ferramenta, ícone, print de página pública | esta etapa |
| Forma, diagrama, celular, calendário, chip, gráfico, card | o render, no código |
| Tela logada, gravação pessoal, foto de Johann ou do cliente | Johann manda |
| Foto ou vídeo de banco | só com fonte de licença clara; senão, Johann manda |

## Fontes
- **Logo:** primeiro a biblioteca fixa; depois fontes oficiais em SVG e o Iconify (coleções `logos`, `devicon`). Pesquisar fontes atuais e licenças antes de escrever o script.
- **Ícone:** Iconify, uma opção de cada coleção para dar variedade (Lucide, Phosphor, Tabler…). SVG de uma cor; o render recolore na cor de destaque do perfil do vídeo.
- **Print de site:** navegador sem interface, na largura de celular (o vídeo é vertical), sem banner de cookies.

## Como mostrar
- **Uma folha de contato numerada por rodada** (uma imagem só, opções lado a lado sobre o fundo claro do perfil do vídeo).
- Antes, descartar o que está claramente errado (marca errada, logo antigo, página não carregada).
- A opção 1 é a recomendação. Johann responde por número ("a1 1, a3 2, a4 eu mando").
- Perguntar quais vão para a biblioteca fixa.

## Licenças
- Logos: marca oficial, sem redesenhar nem distorcer. Sem a oficial, fica faltando; nunca um "parecido".
- Ícones de coleções abertas (MIT, ISC, Apache, CC BY); CC BY pede crédito em `Assets\creditos.md`.
- Print: só página pública. Imagem sem licença clara não entra.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `assets_buscar.py` | busca logos/ícones/prints e monta a folha de contato numerada | não baixar de fonte sem licença; SVG preferido |

Na primeira vez, escreva, teste e anote o uso aqui.
- **Uso (testado em 18/11, vídeo teste-naodependa):** `$env:PYTHONIOENCODING="utf-8"`;
  1. o Claude escreve `_CLAUDE\assets\pedido.json` (`[{"id":"a02","nome":"google","opcoes":["logos:google-icon","logos:google","simple-icons:google"]}]`; ids do Iconify `coleção:nome`);
  2. `python _ferramentas\scripts\assets_buscar.py <pasta> buscar <pedido.json>` → SVGs em `Assets\_opcoes\`, `opcoes.json` e a folha `folha_vNN.png` (renderizada pelo Chrome/Edge sem interface; o FFmpeg não lê SVG);
  3. `python ... escolher a02=1 a03=1` → copia para `Assets\<id>_<nome>.svg` e grava `assets.itens` (fonte, licença).
- **Licenças vistas:** coleções `logos` e `simple-icons` do Iconify são CC0 (sem crédito); logos continuam sendo marcas: usar sem redesenhar. A API do Iconify recusa pedido sem User-Agent (403).

## Resumo e aprovação
O que entrou (arquivo, fonte, licença), o que faltou e o que **Johann** precisa mandar, com o nome de arquivo esperado. O motion constrói com um marcador visível no lugar do que faltar. Com as escolhas feitas, marque `concluido` e sugira `/clear` e `/edit`.

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto.
- Falar com Johann em português, de forma curta.
