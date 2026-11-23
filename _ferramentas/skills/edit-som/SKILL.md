---
name: edit-som
description: "Coloca os efeitos sonoros em camadas e a música de fundo, alinhados ao que se vê e nivelados pela voz, iguala o volume final e faz o render final 1080×1920. Use em /edit-som, após a edit-camera."
---

# edit-som

O som entra por último, sobre corte, animações e câmera travados. Decide **onde** entra som, **qual** e **como se empilha**, escolhe a música, e faz o **render final**.

- **Lê:** estado (`cortes`, `motions` + `eventos.json`, `camera` + `eventos_camera.json`, `legendas`), `Docs\briefing.md` (clima da música), perfil `estilo-som.md`, catálogo da biblioteca.
- **Escreve:** bloco `sfx` (itens `sfx01…`) e `musica` no estado; `_CLAUDE\som\`; `Renders\<projeto>_som_vNN.mp4` (revisão) e `Renders\<projeto>_final_vNN.mp4`.
- **Próximo passo:** fim do vídeo.

Se `camera` não estiver `concluido`, pare e sugira terminar.

## Regras comuns
Antes de começar, leia `~/.claude/skills/edit/regras-comuns.md` (uma vez por sessão).

## Perfil
`estilo-som.md` do perfil do vídeo (`perfis\<perfil>\`); quando ele disser outra coisa, vale o perfil (o `minimalista` pede só ~6–10 efeitos baixos, junto com a imagem, e música a confirmar). Exemplo do `padrao`: densidade (~1 efeito a cada 2–5 s, preso a mudança visual), batida 1–2 frames antes da imagem, whoosh começando ~0,5 s antes e com pico no corte, voz sem tratamento, final −14 LUFS.

## Biblioteca
- `C:\Users\deuse\OneDrive\Documentos\edicao-video-ytb\sfx\` (click, extras, impact, pop, riser, whoosh). **Não reorganizar** a pasta de Johann.
- Catálogo em `_ferramentas\sfx_catalogo.json`, gerado por script na primeira vez e atualizado quando entrar som novo: duração útil (sem silêncio inicial), **tempo até o pico**, forma (ataque seco/crescendo), brilho, favoritos, "a conferir".
- Músicas: `musicas\` (Epidemic Sound).
- **Epidemic Sound (pedido 19/11):** sons, SFX e música também podem vir da conexão MCP do Epidemic Sound (`mcp__epidemic-sound__SearchSoundEffects`, `SearchRecordings`, `DownloadSoundEffect`, `DownloadRecording`). Baixado e aprovado, o arquivo é **copiado** para a pasta certa de `sfx\` ou `musicas\` e o catálogo é atualizado (`sfx_catalogo.py`). Arquivo mandado por Johann segue o mesmo caminho (ex.: `riser_04_inicio-metalico.mp3`, 19/11). Escolher pelo clima do briefing; se o briefing não disser, propor 1–2 com o porquê.

## Ofício
1. **O som segue o que se vê.** Evento visível pede som; jump cut sem mudança de plano e o que acontece sob tela cheia, não. Movimento visível de câmera (chegada rápida, aceleração antes do corte, punch, rampa) é como uma animação.
2. **Um protagonista por momento;** até 3 camadas (principal, grave só nos fortes, apoio/doce), cada uma numa faixa diferente.
3. **Antecipação e resolução:** riser termina no evento e corta seco; ~0,5 s de respiro antes do impacto.
4. **Escalada:** o maior impacto no ápice do gancho; no corpo, nada maior.
5. **Sincronia:** impacto com o transiente no frame do evento; **whoosh com o pico** no frame da troca/chegada; pop, clique, ding começam no evento; 1–2 frames adiantado quando casa com a percepção (perfil).
6. **Combina com o material:** grande e lento → whoosh grave e longo; pequeno e rápido → curto e agudo; interface → clique/pop; dinheiro → `extras` (cash), etc.
7. **Variação:** não repetir o mesmo arquivo em ~20 s.
8. **Nível:** efeitos bem abaixo da voz, nivelados pela loudness da voz (alvo por categoria e camada no perfil, teto de pico). **A voz não recebe filtro.**
9. **Música:** baixa sob a voz (ducking pela presença da voz), entra no começo, sai com fade no fim; cortar num ponto musical se possível.
10. **Volume final:** igualar o vídeo inteiro a −14 LUFS (pico real ≤ −1 dBTP), sem compressor na voz. Na primeira vez, confirmar com Johann (anotado como sugestão no perfil).

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `sfx_catalogo.py` | gera/atualiza o catálogo da biblioteca | pular silêncio inicial; medir pico |
| `som_eventos.py` | junta cortes, câmera, animações e eventos do motion no tempo da sequência, com id estável e a palavra dita; mede a loudness da voz | evento sob tela cheia não conta |
| `som_gravar.py` | do rascunho (evento, camada, arquivo, alinhamento) → posição exata e nível de cada som; avisos (não achado, repetido, sem principal, colados) | alinhar pelo pico/início conforme o tipo |
| `montar.py` (estende) | mixa voz + efeitos + música; revisão 540×960 com contador; **final 1080×1920 sem contador**, −14 LUFS | fades de 1 frame em cada efeito; nunca sobrescrever render |

Na primeira vez, escreva os que faltam, teste e anote o uso aqui.
- **Uso (testado em 19/11, vídeo teste-naodependa):** `$env:PYTHONIOENCODING="utf-8"`; scripts em `_ferramentas\scripts\`:
  1. `python sfx_catalogo.py` → `_ferramentas\sfx_catalogo.json` (só lê arquivos novos; `--forcar` refaz). A biblioteca muda: conferir o catálogo antes de escolher;
  2. eventos: `_CLAUDE\motion\eventos.json` (motion) + `_CLAUDE\camera\eventos_camera.json` — ler os dois (ainda não há `som_eventos.py` separado);
  3. o Claude escreve `_CLAUDE\som\rascunho.json` (`id, tempo, arquivo (relativo à biblioteca), alinhar pico|inicio, camada, ganho, max, evento`);
  4. `python som_gravar.py <pasta>` → `_CLAUDE\som\sfx_vNN.wav` + bloco `sfx`; corrigir todos os avisos (repetido < 20 s, principais colados, arquivo fora do catálogo);
  5. música no estado: `estado.py --set musica '{"arquivo":…,"inicio":2.0,"volume_db":-14,"fade_out":1.5,"limiar":0.02,"razao":6}'`;
  6. `python montar.py <pasta> som` (revisão; loudnorm de 1 passada ≈ −15 LUFS) e, aprovado, o final em 2 passadas (medir com `loudnorm=print_format=json`, gravar em `som.loudnorm_medido`, depois `montar.py <pasta> final --final`).
- **Perfil `padrao` (23/11):** o passo 3 sai pronto com `python som_padrao.py <pasta>` (cada evento do motion vira o som do seu tipo, câmera onde nada marca, whoosh de chegada na volta de tela cheia, sem repetir em 20 s). Ler o rascunho e conferir os sons fora do comum antes do `som_gravar.py`. Lote isca-playbook: 45–77 sons por vídeo, aprovado com 1 ajuste (que já está no script).
- **Perfil `minimalista` (20/11):** o passo 3 sai pronto com `python som_minimalista.py <pasta> [variacao]` (modelo do 3874: abertura, flash do gancho, tela branca, cards, volta e fechamento). Em lote, use `variacao` 0, 1, 2… para os cards não soarem iguais; música variando entre as de `musicas\` (fora a de Natal). Lote 20/11: 19–26 sons por vídeo, aprovado sem ajuste.
- **Visto no 1º vídeo:** 50 sons em 54 s (~0,9/s) para motion denso; alvos de pico por categoria no topo do `som_gravar.py`.

## Passo a passo
1. Status e pendências.
2. Catálogo (se faltar ou se a biblioteca mudou).
3. `som_eventos.py`; ler a lista com a ideia de cada animação.
4. Rascunho dos sons numerados e da música; `som_gravar.py`; corrigir avisos.
5. `montar.py` → revisão (`_som_vNN`), em segundo plano.
6. Com o "aprovado", render **final** 1080×1920 (`_final_vNN`), em segundo plano; conferir: 1080×1920, 30 fps, duração, loudness medida.

## Resumo no chat
Quantos sons e de que tipo, a música escolhida e por quê, a loudness final, o caminho do vídeo. Marque `aguardando_aprovacao`.

## Revisão
Por número: "sfx12 mais baixo" (−3 dB), "sfx05 tira", "troca o sfx07" (outro do mesmo papel), "sfx03 um frame antes"; música: "troca a música", "música mais baixa". Agrupar pedidos, nova versão. Anotar aprendizados (sons favoritos e níveis vão para o perfil).

## Aprovação
Render final entregue e aprovado:
1. **Entrega:** copie (nunca mova) `Renders\<projeto>_final_vNN.mp4` para `C:\Users\deuse\OneDrive\Documentos\edicao-video-ytb\entrega videos\DD-MM - ASSUNTO\` (ex.: `19-11 - MARKETING`): uma pasta por dia (data da aprovação) e assunto, criada se não existir; todo vídeo do mesmo dia e assunto vai para a mesma pasta. O assunto vem do briefing; se não estiver claro, pergunte a Johann. Não sobrescreva arquivo que já esteja lá.
2. Marque `som` como `concluido`, diga onde o vídeo foi entregue e quantos aprendizados ficaram anotados, e sugira `/edit aprendizados` quando houver vários.

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto (nem da biblioteca de sons).
- Falar com Johann em português, de forma curta.
