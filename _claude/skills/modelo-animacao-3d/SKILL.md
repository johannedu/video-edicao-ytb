---
name: modelo-animacao-3d
description: "Faz vídeos no estilo Animação 3D: explicador vertical 100% animado, sem ninguém na câmera, onde uma narração conta uma situação e um mundo de brinquedo low-poly (bonecos de blocos com cabeção e olhos de ponto, casinhas, ruas, prédios, interiores de casa de bonecas) encena cada frase na palavra exata. Por cima, um HUD branco de contorno preto grosso: placar de tempo (HORA 00 → 72), contador de progresso (3/7), etiquetas com bolinha (• SEM LUZ), palavra-chave amarela gigante, cartões, balões e o selo do criador; legenda branca pesada em blocos de 1 a 3 palavras. Dois roteiros-base: Relógio (Hora 0, Hora 4... cada problema puxa um item: 'Por isso, ...') e Corrente ('Mas... Então você... Essa é a ...'). Traz kit pronto em Remotion + three.js (boneco, cenários, câmera, HUD, legenda, sons, render −14 LUFS). Use quando Johann pedir 'animacao-3d', 'animação 3D', 'vídeo animado com bonequinhos', 'estilo hora a hora', 'explicador 3D', ou mandar um roteiro/narração para virar desenho 3D. Entrega MP4 1080×1920."
---

# Modelo Animação 3D

Um explicador **sem rosto**: a voz narra uma situação concreta e um **mundo de brinquedo low-poly** encena cada frase. Bonecos de blocos (cabeção cúbico, olhos de ponto, bochecha rosada), casas, fachadas com placa, ruas, prédios ao fundo, interiores sem a parede da frente. A câmera **nunca para**: cada frase é uma cena, com corte seco entre cenas e aproximação/giro lento dentro delas. Por cima, um **HUD de jogo**: placar de tempo, progresso "3/7", etiquetas "• SEM LUZ", a palavra-chave em **amarelo gigante com contorno preto**, cartões brancos de contorno grosso, balões de fala, e a legenda branca pesada em blocos de 1 a 3 palavras.

**O modelo é um estilo, não um assunto.** As referências são sobre o kit de emergência de 72 horas e sobre o perfil do Google de um escritório de advocacia; o vídeo de Johann pode ser sobre qualquer coisa que tenha **uma pessoa vivendo uma situação passo a passo** (atendimento, prazos, marketing jurídico, finanças, rotina, processos).

## O que define o estilo (não negociar)
- **Uma cena por frase** (corte a cada 2–4 s), sempre na palavra que nomeia o que aparece.
- **O mundo explica, o HUD organiza**: o 3D mostra a situação (o boneco, o lugar, o objeto); o HUD diz o nome dela (etiqueta, título amarelo, cartão).
- **Fio condutor visível o vídeo todo**: um placar (HORA/DIA/PASSO) e/ou um progresso (n/7) que sobe a cada solução.
- **Problema → solução**: o problema bate (baque, etiqueta vermelha, boneco preocupado); a solução entra com pop, título amarelo e o progresso sobe (acerto).
- **Fecho em lista**: o resumo de tudo que foi nomeado (checklist) + CTA de comentar ("comenta o número", "comente MAPA / PLACA").
- **Câmera viva, mundo simples**: cores chapadas, sem textura, sem realismo, sem marcas reais; telas de app genéricas com "exemplo ilustrativo".

## Antes de começar
1. Leia **[references/estilo.md](references/estilo.md)** (paleta, HUD, legenda, câmera, ritmo, sons) e **[references/roteiro.md](references/roteiro.md)** (as duas estruturas e como escrever a narração).
2. Veja as referências: `references/exemplo/quadros-ref1.jpg` (Relógio, 72 horas) e `quadros-ref2.jpg` (Corrente, perfil do Google), com a análise frase a frase em `references/exemplo/roteiro-cenas.md`. A demo feita com o kit está em `references/exemplo/demo.mp4`.
3. Pergunte **uma vez**, numa mensagem só: o **tema** (ou o roteiro pronto), **de onde vem a voz** (Johann grava só o áudio · áudio de um vídeo dele · voz da Epidemic Sound em pt-BR), o **@ e a foto** para o selo (opcional), e o **objeto/contador** do fio condutor se ele já tiver ideia.

## Passo a passo
1. **Roteiro** (se não veio pronto): escreva em `roteiro.md` seguindo `references/roteiro.md`. Johann aprova antes de gravar. Frases curtas, uma imagem por frase, números só se forem verdade (fonte) ou com "exemplo ilustrativo".
2. **Projeto**: copie `assets/template/` para `C:\Users\deuse\Videos\animacao-3d-<assunto>\` (**fora do OneDrive**) e rode `npm install`. Se o npm avisar de `install-scripts` bloqueados, ignore: o render funciona.
3. **Voz (padrão: ElevenLabs, voz Matheus - Friendly and Energetic)**: texto da narração em `work/narracao.txt` (números por extenso) e `python scripts/voz_eleven.py work/narracao.txt`: gera `public/narracao.wav` e `public/palavras.json` de uma vez (pula o passo 4). Não use a clonada "EDUARDO LAQUILA" até Johann liberar. Se Johann gravar a própria voz, siga o passo 4.
4. **Palavras (só para voz gravada)**: transcreva no ElevenLabs Scribe com o fluxo do estúdio (`_ferramentas/scripts/transcrever.py` numa pasta com `_CLAUDE/midia/<nome>_16k.wav`) e converta: `python scripts/palavras.py <scribe_raw.json>` → `public/palavras.json`. Confira os números escritos ("12" vs "doze").
5. **Plano**: reescreva `src/plano.tsx` (o exemplo da demo mostra tudo): os tempos `T` com `wordT`/`fraseT`, as `CENAS` (uma por frase: céu, câmera de→para, peças 3D, HUD da cena, altura da legenda), o `HUD_FIXO` (placar, progresso, selo), os `SONS` e os `DESTAQUES` da legenda. Detalhes e receitas em **[references/manual.md](references/manual.md)**.
6. **Prévia**: `node scripts/stills.mjs 1.5 4 7 ...` (um segundo por cena) e abra `out/stills/folha.jpg`. Confira: nada atrás do placar, legenda no espaço vazio, boneco inteiro no quadro, texto legível. **No máximo 2 rodadas** antes do render.
7. **Render**: `node scripts/render.mjs` → `out/final.mp4` (1080×1920, BT.709, −14 LUFS). 22 s renderizam em ~30 s nesta máquina. Monte uma folha do final (`ffmpeg -i out/final.mp4 -vf "fps=2/3,scale=220:-1,tile=8x2" -frames:v 1 out/folha-final.jpg`) e olhe antes de entregar.
8. **Entrega**: copie para `entrega videos\DD-MM - ASSUNTO\` (regra do estúdio) e anote o aprendizado da rodada neste SKILL ou no manual.

## Regras de qualidade
- **Nada parado mais de ~2,5 s**: troca de cena, pop de HUD, boneco mudando de pose ou câmera andando.
- **Texto legível no celular**: legenda 96 px, etiqueta 36 px, nada abaixo de 28 px; margem ≥ 56 px das bordas; nada essencial abaixo de y 1600 (barra do Instagram).
- **Placar no topo (y 200–480) é sagrado**: títulos e cartões começam abaixo de y ~520.
- **Número só se for verdade**: dado com fonte, ou tela/valor inventado com o selinho "exemplo ilustrativo".
- **Sem marca real** (logo do Google, WhatsApp, bancos): ícones e telas genéricos. Jurídico: sem promessa de resultado, sem preço, conteúdo informativo (regra da OAB).
- **Sons curtos e baixos** (0,3–0,55): a voz manda. Sem música de batida por cima; se houver trilha, −12 dB abaixo da voz.

## Referências
- `references/estilo.md`: o visual em uma página.
- `references/roteiro.md`: estruturas Relógio e Corrente, regras da narração, CTA.
- `references/manual.md`: como usar o kit (cenas, câmera, boneco, peças, HUD, sons), como criar peças novas e as armadilhas.
- `references/exemplo/`: quadros das duas referências, análise frase a frase, demo renderizada com o kit.
- `assets/template/`: o projeto Remotion pronto (a demo "As primeiras 12 horas" de um cliente sem resposta).
