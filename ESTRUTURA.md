# Estrutura desta pasta (edicao-video-ytb)

Repositório privado do Johann: as ferramentas de edição de reels com o Claude Code e o estado leve de cada vídeo. O `README.md` da raiz é o da skill pública `fluxo-de-edicao` (Lucas Leite), da qual este fluxo nasceu. Para levar tudo para outro PC, ver `LEIA-PC-NOVO.md`.

| Pasta / arquivo | O que tem | Vai para o GitHub? |
|---|---|---|
| `videos/AAAA-MM-DD_nome/` | Um projeto por vídeo: `Brutos/`, `Docs/` (briefing), `Assets/`, `Renders/` e `_CLAUDE/` (estado, transcrição, mapa, motion, legendas, câmera, som) | Só o estado leve (json, md, html). Vídeo, áudio e quadros não vão |
| `videos/*_4x4-*`, `videos/*_leva2-*` | Levas de peças combináveis: hooks, bodies e CTAs. Regras na memória (`lote-4x4x4-hormozi`, `leva2-26-11`). Combinações em `videos/2026-11-24_4x4-combinacoes/` | idem |
| `videos-brutos/` | Brutos que o Johann grava, antes de virar projeto (pasta dele: copiar, nunca mover) | Não |
| `entrega videos/DD-MM - ASSUNTO/` | Finais aprovados, separados por dia | Não |
| `_ferramentas/scripts/` | Scripts do fluxo (índice em `_ferramentas/scripts/README.md`) | Sim |
| `_ferramentas/skills/` | Cópia versionada das skills `edit-*` (as que valem ficam em `~/.claude/skills/`) | Sim |
| `_ferramentas/perfis/<perfil>/` | Estilos de edição: `padrao`, `minimalista`, `organico`, `organico-padrao`, `caixinha`. Cada um tem identidade, estilo-* (cortes, motion, câmera, som), catálogo, peças-base e análises das referências | Sim (os vídeos de referência ficam fora) |
| `_ferramentas/montagem.md` | Decisões da montagem do fluxo (18–19/11) | Sim |
| `_ferramentas/sfx_catalogo.json` | Catálogo da biblioteca de efeitos | Sim |
| `_ferramentas/.venv/` | Python com rembg e onnxruntime-gpu | Não |
| `_claude/memoria/` | Cópia da memória do Claude sobre o projeto (`MEMORY.md` é o índice) | Sim |
| `_claude/skills/` | Cópia de outras skills do Johann: `reel`, `reels-de-teste`, `modelo-maquete`, `modelo-narrador`, `modelo-animacao-3d` | Sim |
| `assets/` | Banco de peças: linhas, ambientações, letterings e animações (pacotes comprados). Descrição em `assets/CATALOGO.md`, miniaturas em `assets/_catalogo/` | Só o catálogo e as miniaturas |
| `marca/` | Base da marca Grupo Laquila (posicionamento, produtos, públicos, copy) | Sim |
| `fontes/` | Fontes usadas nas animações e legendas | Sim |
| `sfx/`, `musicas/` | Biblioteca de efeitos e músicas do Johann (não reorganizar) | Sim |
| `guias/`, `modelos/`, `SKILL.md` | A skill pública `fluxo-de-edicao` (o fluxo genérico) | Sim |
| `instalar-no-pc-novo.ps1`, `LEIA-PC-NOVO.md` | Instalação em outro PC | Sim |

## Como um vídeo anda
`/edit` mostra a etapa e abre a skill certa: iniciar → preparar → cortes → mapa → assets → motion → legendas → câmera → som. Cada etapa grava no `_CLAUDE/projeto.json` (ler e mudar sempre com `estado.py`). Em leva, todos os vídeos chegam à mesma etapa antes de passar para a próxima.
