---
name: edit
description: "Ponto de entrada das skills de edição de reels de Johann: mostra onde o vídeo está (etapas, pendências, alertas, aprendizados anotados) e abre a skill da etapa certa. Também aplica os aprendizados (/edit aprendizados). Use em /edit, ao abrir ou retomar um vídeo, depois de um /clear, ou quando Johann perguntar em que pé está o vídeo."
---

# edit

Fluxo: iniciar → preparar → cortes → mapa → assets → motion → legendas → camera → som (render final)

Antes de tudo, leia `regras-comuns.md` (nesta pasta), uma vez por sessão.

| Etapa | Skill | Modelo sugerido |
|---|---|---|
| iniciar | `/edit-iniciar` | leve (Haiku), esforço baixo |
| preparar | `/edit-preparar` | intermediário (Sonnet), médio |
| cortes | `/edit-cortes` | o mais capaz (Opus), alto |
| mapa | `/edit-mapa` | o mais capaz (Opus), alto |
| assets | `/edit-assets` | leve (Haiku), baixo |
| motion | `/edit-motion` | o mais capaz (Opus), alto |
| legendas | `/edit-legendas` | intermediário (Sonnet), médio |
| camera | `/edit-camera` | o mais capaz (Opus), alto |
| som | `/edit-som` | o mais capaz (Opus), médio |

## /edit
1. **Sem projeto:**
   - Se a pasta atual não tiver `_CLAUDE\projeto.json`, liste os vídeos em `C:\Users\deuse\OneDrive\Documentos\edicao-video-ytb\videos\` com o estilo (`perfil`) e a etapa em que cada um está, agrupados por estilo, e pergunte qual é, ou ofereça a `/edit-iniciar` para um vídeo novo.
   - Se a pasta não parecer um projeto, pergunte se o Claude Code foi aberto no lugar certo.
2. **Status:** rode `estado.py <pasta> status` (regras comuns, seção 3) e mostre de forma curta, começando pelo **estilo do vídeo** (`perfil`): as etapas, as pendências, os alertas e quantos aprendizados estão anotados.
3. **Próximo passo:** diga qual é e pergunte se segue. Com o "sim", abra a skill da etapa e siga as instruções dela.
   - **Etapa aguardando revisão:** o próximo passo é continuar essa mesma etapa, nunca pular.
   - **Alerta de algo desatualizado** (ex.: o corte mudou depois do motion): mostre primeiro e espere a decisão.
   - **Johann pediu outra etapa:** abra essa.
   - **Etapa marcada `nao_precisa`:** pule e diga por quê numa linha.
4. **Uma etapa por vez.** Não encadear etapas sozinho e não dar `/clear` (isso é sempre de Johann).
5. **Modelo:** lembre, numa linha, o modelo sugerido para a etapa (tabela acima). Trocar logo depois do `/clear` não custa nada.

## /edit aprendizados
Siga a seção 8 das regras comuns.

## Regras
- Não editar vídeo nem rodar scripts de etapa: isso é das skills de cada etapa.
- Nunca mover, renomear ou apagar arquivos do projeto.
- Para mudar o próprio fluxo (etapas, ordem, ferramentas), Johann usa `/fluxo-de-edicao` (a skill em `C:\Users\deuse\OneDrive\Documentos\edicao-video-ytb\`).
