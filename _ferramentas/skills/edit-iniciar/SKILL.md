---
name: edit-iniciar
description: "Abre um vídeo novo: cria a pasta do projeto, copia o bruto (e o roteiro, se houver), cria o estado do vídeo e organiza o briefing que Johann dita. Use em /edit-iniciar, no começo de cada vídeo."
---

# edit-iniciar

Abre o projeto e organiza o briefing. Não analisa nenhum arquivo de mídia (isso é da `/edit-preparar`).

- **Lê:** a raiz `C:\Users\deuse\OneDrive\Documentos\edicao-video-ytb\` e o que Johann disser.
- **Escreve:** a pasta `videos\AAAA-MM-DD_Nome\` com as subpastas; `_CLAUDE\projeto.json`; `Docs\briefing.md`; `_CLAUDE\aprendizados.md` vazio.
- **Próximo passo:** `/edit-preparar`

## Regras comuns
Antes de começar, leia `~/.claude/skills/edit/regras-comuns.md` (uma vez por sessão).

## Passo a passo
1. **Projeto já iniciado** (existe `_CLAUDE\projeto.json` na pasta atual ou na escolhida): não sobrescreva nada; mostre o status e pergunte se é só para atualizar o briefing.
2. **Que vídeo é:**
   - pergunte o nome curto (sem acento e sem espaço) ou proponha um;
   - a data é a de hoje;
   - o bruto costuma estar em `C:\Users\deuse\OneDrive\Documentos\edicao-video-ytb\videos-brutos\`; confirme qual arquivo (e o roteiro, se Johann quiser mandar; é opcional).
3. **Criar a pasta** `videos\AAAA-MM-DD_Nome\` com `Brutos\`, `Docs\`, `Assets\`, `Renders\` e `_CLAUDE\`.
   - **Copie** (nunca mova) o bruto para `Brutos\` e o roteiro para `Docs\`, dizendo o tamanho antes.
4. **Script de estado:**
   - se `_ferramentas\scripts\estado.py` não existir, escreva-o agora (comandos na seção 3 das regras comuns), com a lista de etapas de lá e os alertas de "algo aprovado mudou depois" (guarde, em cada etapa aprovada, uma assinatura do que ela leu da etapa anterior). Teste numa pasta de teste em `_CLAUDE\_lixo\` e anote o uso aqui;
   - se `_ferramentas\scripts\tempo.py` não existir, escreva também: segundos↔frames a 30 fps e timecode `M:SS,d`;
   - crie o `projeto.json` com projeto, perfil (o escolhido no passo 5), todas as etapas `pendente` e `iniciar` em andamento. Commit dos scripts no Git da pasta raiz.
   - **Uso (testado em 18/11):** `$env:PYTHONIOENCODING="utf-8"` e depois `python _ferramentas\scripts\estado.py <pasta do vídeo> --criar --projeto <AAAA-MM-DD_Nome> --perfil <perfil>`; em seguida `--set midia.brutos '["Brutos/<arquivo>"]'` e `--set docs.briefing Docs/briefing.md`. Caminhos aceitam índice de lista (`cortes.segmentos.0.inicio`). Ao marcar uma etapa `concluido`, o script guarda a assinatura do que ela leu e o `status` alerta se mudar depois. Antes de existir o `.venv`, usar o `python` do sistema (3.11; só biblioteca padrão). `tempo.py`: `s2f`, `f2s`, `tc`, `parse` (ou `from tempo import ...`).
5. **Estilo (perfil):** liste as pastas em `_ferramentas\perfis\` com uma linha de cada (do `identidade.md`) e pergunte qual estilo é este vídeo. Sem resposta clara, não assuma: pergunte de novo. Faça isso **antes** do passo 4, para criar o `projeto.json` já com o perfil certo. Para trocar depois: `estado.py <pasta> --set perfil <nome>` (só antes do `mapa`; depois disso, avise que mapa, motion e legendas precisam ser refeitos).
   - **Vários vídeos de uma vez (lote):** se Johann mandar vários brutos juntos (ex.: "esses 5 no padrao, esses 5 no minimalista"), monte uma tabela numerada `bruto → nome curto → estilo`, mostre e espere o "sim". Depois crie todas as pastas e `projeto.json` de uma vez. O briefing é pedido um por um ou, se Johann preferir, um briefing só para o lote, copiado em cada vídeo.
6. **Briefing:** peça numa mensagem curta, sem formulário: "Me conta, do jeito que vier, sobre o que é esse vídeo e qualquer direcionamento que você já tenha: se é anúncio ou orgânico, para quem, o CTA do final, e a música (qual clima, ou sem música)."
   - **Organize sem inventar:** preserve as palavras e a intenção de Johann. Nada de acrescentar tom, público ou ideia que não foi dita.
   - **Seções:** sobre o vídeo; tipo (anúncio ou orgânico) e CTA; direcionamentos gerais; observações por etapa (cortes, motion, legendas, câmera, som e música, outros). Omita as vazias.
   - **Indicações do roteiro** (se houver roteiro com notas visuais): copie para "observações por etapa → motion", marcando que vêm do roteiro.
   - **Termos técnicos, marcas e nomes próprios:** liste numa seção "termos" (vão como contexto para a transcrição e para a grafia das legendas).
   - Salve em `Docs\briefing.md` e mostre. Pergunte de volta só se algo estiver realmente ambíguo.
7. **Encerrar:** marque `iniciar` como `concluido`, diga o que falta para a próxima etapa (bruto na pasta) e sugira `/clear` e `/edit`.

## Regras
- Nunca mover, renomear ou apagar arquivos de Johann: copiar.
- Falar em português, de forma curta.
