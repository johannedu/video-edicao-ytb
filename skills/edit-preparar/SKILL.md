---
name: edit-preparar
description: "Prepara o bruto do iPhone para a edição: inventário, normaliza (30 fps constantes, rotação), transcreve com tempo por palavra no ElevenLabs Scribe, acha as notas de edição faladas e mapeia as pausas e hesitações. Use em /edit-preparar, após a edit-iniciar."
---

# edit-preparar

Transforma o bruto em algo que o Claude consegue ler: arquivo normalizado, transcrição com tempo por palavra, pausas e notas faladas. Não corta nada.

- **Lê:** estado (`midia`, `docs`), `Docs\briefing.md` (seção "termos"), o roteiro (se houver, só para grafia).
- **Escreve:** `_CLAUDE\midia\` (arquivo normalizado e áudio), `_CLAUDE\transcricao\` (palavras, frases, pausas), blocos `midia`, `transcricao`, `notas_edicao` no estado.
- **Próximo passo:** `/edit-cortes`

Se `iniciar` não estiver `concluido`, pare e sugira terminá-la.

## Regras comuns
Antes de começar, leia `~/.claude/skills/edit/regras-comuns.md` (uma vez por sessão).

## Primeira vez de todas (ambiente)
- **Python:** criar `_ferramentas\.venv` (Python 3.11) e instalar só o que for usado (ex.: `numpy`, `opencv-python`, `requests`). Explicar e pedir o "sim" antes.
- **ElevenLabs:** Johann cria a conta e a chave de API (o Claude não digita a chave). Guiar para gravar em variável de ambiente do usuário:
  `[Environment]::SetEnvironmentVariable("ELEVENLABS_API_KEY", "<cole aqui>", "User")` — Johann roda no próprio terminal; depois, reabrir o Claude Code. Conferir só se a variável existe, nunca imprimir o valor.
- Antes de escrever o script, pesquisar a documentação atual da API de speech-to-text da ElevenLabs (modelo Scribe, parâmetros de tempo por palavra, eventos de áudio, idioma, termos/keyterms, limites e preço) e confirmar o custo aproximado com Johann.

## Ofício
- **Inventário** (ffprobe): duração, fps (média e se é variável), resolução, rotação, codec, se tem áudio, data de gravação. Alertas: ilegível, sem áudio, VFR (esperado no iPhone), HDR/Dolby Vision (o iPhone grava HDR por padrão: converter para SDR **sem** mudar a aparência além do necessário, e avisar).
- **Normalizar** para `_CLAUDE\midia\<nome>_30fps.mp4`: 30 fps constantes, rotação aplicada, vertical 1080×1920 (ou a resolução nativa, se maior, para dar margem ao zoom da câmera), áudio intacto (sem filtro). Sem correção de cor. **Todos os tempos do projeto usam este arquivo.**
- **Áudio para transcrever:** extraído do normalizado (WAV ou formato aceito pela API, mono). O áudio principal é o do bruto (microfone).
- **Transcrição (Scribe):**
  - idioma português; tempo por palavra; eventos de áudio ligados (risada, respiração etc. ajudam o corte); passar os "termos" do briefing quando a API aceitar;
  - **duas vozes:** ligar a separação de falantes (diarização) quando a API oferecer e medir o nível de áudio de cada frase. Marcar em `frases.txt` quem fala: `[P]` principal (voz mais alta, microfone) e `[B]` bastidor (mais baixa). Na dúvida, `[?]`. A etapa de cortes tira todo `[B]` (perfil `estilo-cortes.md`);
  - guardar a resposta bruta em `_CLAUDE\transcricao\scribe_raw.json` (é paga: nunca transcrever de novo sem necessidade);
  - **hesitações:** manter tudo o que vier ("ééé", "hum", recomeços). Nada de limpar o texto;
  - **conferir o que foi engolido:** trechos com energia de áudio e sem palavra viram alerta para a etapa de cortes (retranscrever só esses trechos, se forem longos);
  - o roteiro serve só para conferir grafia. Nunca troque o que foi falado pelo texto do roteiro.
- **Pausas:** mapear trechos sem fala acima de ~0,3 s (pelos tempos das palavras, com o `silencedetect` do FFmpeg de apoio). Esta etapa só mapeia; quem corta é a próxima.
- **Notas de edição faladas** ("nota de edição" … "fim da nota"): opcionais (muitos brutos não têm). Procurar tolerando variações; cada nota vale para o que acabou de ser falado, salvo se disser outra coisa; anotar início e fim (incluindo as expressões), texto, interpretação curta e etapa. Abertura sem fechamento: termina na próxima pausa ≥1 s, com confiança baixa.
- **Saída para o Claude ler:** `_CLAUDE\transcricao\frases.txt`, uma frase por linha com timecode, pausas marcadas (`[pausa 0,8s]`), hesitações e eventos visíveis. O arquivo por palavra é só para os scripts.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `inventario.py` | ffprobe do bruto, alertas | rotação no metadado do iPhone; VFR; HDR |
| `normalizar.py` | gera o arquivo 30 fps constante | não aplicar filtro de cor; manter sincronia do áudio (conferir duração antes/depois) |
| `transcrever.py` | chama o Scribe, guarda o bruto, gera palavras/frases/pausas | chave só por `ELEVENLABS_API_KEY`; não reenviar se o bruto já existe; tempos no arquivo normalizado |
| `notas.py` | acha notas faladas | variações de transcrição ("nota de ediçã", "fim de nota") |

Na primeira vez, escreva os que faltam em `_ferramentas\scripts\`, teste e anote o uso aqui. Nos próximos vídeos, reaproveite.
- **Uso (testado em 18/11, vídeo teste-naodependa):** `$env:PYTHONIOENCODING="utf-8"`; scripts em `_ferramentas\scripts\`:
  1. `python inventario.py <bruto>`
  2. `python normalizar.py <bruto> <pasta do vídeo>` → `_CLAUDE\midia\<nome>_30fps.mp4` + `<nome>_16k.wav` (copia sem reencodar quando já é 30 fps CFR SDR)
  3. `python transcrever.py <pasta> --termos "a;b;c"` → `scribe_raw.json` (scribe_v2, `language_code=por`, diarize, tag_audio_events, keyterms; ~US$0,20/h + keyterms; não reenvia se já existe)
  4. `python processar_transcricao.py <pasta>` → `palavras.json`, `frases.json`, `pausas.json`, `frases.txt` com `[P]/[B]/[?]` pelo nível de cada falante (grátis, roda de novo à vontade)
  5. `python notas.py <pasta>` → `notas.json`
- **Python:** o do sistema (3.11) já tem `numpy`, `opencv` e `requests`; o `.venv` só será criado se faltar algo.
- **Visto no 1º vídeo:** o Scribe (v2) devolveu o texto **sem** "ééé" e sem eventos de áudio; hesitações têm de ser achadas pela energia na etapa de cortes. A gravação vem em **pares**: o bastidor lê a frase do roteiro (~17 dB mais baixo) e o apresentador repete. As "suspeitas" de pausa costumam ser respiração entre B e P.

## Passo a passo
1. Status e pendências (`estado.py <pasta> status`).
2. Inventário e alertas.
3. Normalizar (em segundo plano) e conferir: duração igual, 30 fps constantes, áudio em sincronia (conferir uma palavra marcante no começo e no fim).
4. Transcrever, gerar frases e pausas, procurar trechos engolidos.
5. Notas faladas.
6. Gravar os blocos no estado.

## Resumo no chat
Curto: duração, fps original → 30, alertas, quantas palavras/frases, quantas pausas longas, notas encontradas (ou nenhuma), trechos suspeitos e o custo da transcrição. Mostre as primeiras linhas de `frases.txt` para Johann conferir a qualidade.

## Aprovação
Sem revisão de vídeo nesta etapa: se a transcrição estiver boa, marque `concluido` e sugira `/clear` e `/edit`.

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto.
- Falar com Johann em português, de forma curta.
