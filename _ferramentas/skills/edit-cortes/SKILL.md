---
name: edit-cortes
description: "Faz o corte do reel: tira erros e sobras (ééé, gaguejos, respirações, frases erradas, retomadas, pausas), fica com o melhor take de cada frase, pode propor o gancho, e entrega um vídeo leve para revisar. Use em /edit-cortes, após a edit-preparar."
---

# edit-cortes

O corte limpo e apertado: de ~2:30 de bruto para ~40–60 s. Sem zoom, animação ou efeito. Tira só erros e sobras; **nunca tira frase inteira por conteúdo**.

- **Lê:** `_CLAUDE\transcricao\frases.txt`, estado (`transcricao`, `notas_edicao`, alertas de trechos engolidos), `Docs\briefing.md`, perfil `estilo-cortes.md`.
- **Escreve:** bloco `cortes` (segmentos) e `marcadores` no estado; `Renders\<projeto>_cortes_vNN.mp4`.
- **Próximo passo:** `/edit-mapa`

Se `preparar` não estiver `concluido`, pare e sugira terminá-la.

## Regras comuns
Antes de começar, leia `~/.claude/skills/edit/regras-comuns.md` (uma vez por sessão).

## Perfil
`estilo-cortes.md`: quanto ar entre as frases (apertado), o que fazer com hesitação, liberdade de gancho.

## Ofício
- **Leia por frase, decida por frase.** O arquivo por palavra só é aberto para um trecho específico, por script.
- **Duas vozes:** usar só a voz principal (`[P]`, a mais alta, do microfone). Todo bastidor (`[B]`) sai: falas da outra pessoa, combinados, reações. `[?]` vira marcador.
- **Takes:** frases repetidas ou parecidas, recomeços, frases abandonadas, "pera", "de novo", "vou repetir". Espere várias tentativas por trecho.
- **Escolha do take, nesta ordem:** 1) a nota de edição sobre aquele trecho; 2) o último take completo; 3) se o último tropeçou e um anterior está limpo, o anterior. Com dois bons e escolha difícil, escolha um e **marque** o outro.
- **Antes de descartar uma frase como incompleta**, procure outro take dela que a transcrição tenha perdido (trecho com som e sem palavra).
- **Escolhe e descarta entre ideias e takes, nunca no meio da frase.**
- **Pausas:** corta todas as consideráveis (ritmo apertado; folga do perfil).
- **Hesitações** ("ééé", "hum", respiração alta): o Scribe marca. Corta quando isolada por silêncio dos dois lados; colada na fala, corta só se o script de bordas achar um ponto limpo de energia, senão fica e vira marcador.
- **Notas de edição:** o trecho inteiro sai.
- **Ordem:** a gravada. **Gancho:** pode propor trazer uma frase forte para o começo (marcador `sugestao`), mas só aplica com o "sim" de Johann.
- **Duração:** se passar muito de ~60 s só com erros e sobras tirados, avise; não corte conteúdo por conta própria.
- **Na dúvida, não corta e marca.**

## Bordas (script)
- O Claude dá início e fim aproximados nas palavras de borda. O script ajusta cada borda pela **energia do áudio**, aplica a folga do perfil (para não comer sílaba) e arredonda para frames (`tempo.py`).
- Muleta curta que a transcrição não escreveu (energia colada na palavra de borda): mantém e cria marcador.
- Junções de áudio com crossfade curto (2 frames) para tirar estalos.

## Marcadores
`duvida_take` (onde está o outro take), `hesitacao` (pensou em cortar e não cortou), `nota` (nota de baixa confiança), `sugestao` (gancho/reordenação), `alerta` (transcrição ruim no trecho). Ancorados no tempo do arquivo normalizado. No vídeo de revisão, aparecem como um texto pequeno com o id (`m003`) no canto, durante o trecho.

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `cortes_bordas.py` | ajusta bordas por energia, folga, frames; grava segmentos | não comer sílaba; não rodar sobre cortes já ajustados à mão |
| `montar.py` | **monta o vídeo a partir do estado** (nesta etapa: só os segmentos + marcadores + contador); as próximas etapas acrescentam camadas (motion, legendas, câmera, som) | concatenar com tempos em frames exatos; crossfade de áudio de 2 frames nas junções; revisão 540×960 com contador `M:SS,d` no canto; nunca sobrescrever render |
| `tempo_revisao.py` | converte "em 0:23,5 do vídeo de revisão" para o tempo do arquivo de origem (e o segmento) | usar a mesma lista de segmentos do render citado |

Na primeira vez, escreva os que faltam em `_ferramentas\scripts\`, teste e anote o uso aqui.
- **Uso (testado em 18/11, vídeo teste-naodependa):** `$env:PYTHONIOENCODING="utf-8"`; scripts em `_ferramentas\scripts\`:
  1. o Claude escreve `_CLAUDE\cortes\escolha.json` (`[{"de":"w0018","ate":"w0035","nota":"f002"}]`, ids de `palavras.json`, na ordem do vídeo) e, se quiser, `_CLAUDE\cortes\marcadores.json` (`[{"tipo":"alerta","tempo":65.8,"texto":"..."}]`);
  2. `python cortes_bordas.py <pasta>` → grava `cortes` e `marcadores` no estado (pausas internas ≥0,30 s viram corte deixando 0,14 s de ar; bordas pela energia; som dentro de pausa cortada vira marcador `hesitacao`). `--forcar` para nova versão depois de aprovado; parâmetros `--pausa_max`, `--ar`, `--folga_ini`, `--folga_fim`;
  3. `python montar.py <pasta> cortes` → `Renders\<projeto>_cortes_vNN.mp4` (540×960, contador no canto direito, id do marcador no canto esquerdo) e o mapa em `_CLAUDE\renders\<nome>.json`. O FFmpeg 9 lê o filtro por `-/filter_complex <arquivo>` (o antigo `-filter_complex_script` não existe mais);
  4. `python tempo_revisao.py <pasta> "0:23,5" [--render <nome>]` → segmento, tempo na origem e palavras em volta.
- **Visto no 1º vídeo:** pares bastidor/apresentador → escolha = todas as frases `[P]`; 1:47 → 0:52.

## Passo a passo
1. Status e pendências (`estado.py <pasta> status`).
2. Ler `frases.txt` inteiro; marcar takes, erros, hesitações, pausas.
3. Escrever a lista de segmentos (início/fim aproximados + texto) e os marcadores.
4. Rodar `cortes_bordas.py`, depois `montar.py` (revisão, em segundo plano).
5. **Conferir fatos:** frase com afirmação legal, técnica ou de número que pareça duvidosa vira marcador `alerta` e é citada no resumo, para Johann decidir antes do resto do fluxo (o "SUS, convênio ou particular valem igual" do organico-minimalista4 saiu no fim porque a Lei 605 dá ordem de preferência aos atestados, 20/11).
6. Conferir o arquivo: duração esperada, nenhuma emenda no meio de palavra (ouvir não dá: conferir pelas palavras de borda e pela energia).

## Resumo no chat
Duração do bruto → do corte, quantos segmentos, marcadores por tipo (com a linha de cada um), a sugestão de gancho (se houver) e o caminho do vídeo. Marque `aguardando_aprovacao`.

## Revisão
Johann assiste e pede pelo chat, por tempo do vídeo de revisão ("em 0:12 volta a frase") ou por marcador ("m003 usa o outro take"). Converter com `tempo_revisao.py`, ajustar só o citado, nova versão. Anotar aprendizados no caderno. Se Johann contradiz algo que o Claude afirmou, reconheça.

## Aprovação
Marque `concluido` (o corte trava; se mudar depois, o status avisa o que refazer), diga quantos aprendizados ficaram anotados e sugira `/clear` e `/edit`.

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto.
- Falar com Johann em português, de forma curta.
