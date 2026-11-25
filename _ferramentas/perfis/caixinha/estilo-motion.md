# Estilo de motion — caixinha

Origem: ref `Dfive8MR83X` (laquilamarketing, 52,7 s) analisada em 25/11/2026 por quadros e brilho medido quadro a quadro (`analises/`). Tendência, não regra. Numeração igual à do ofício de motion.

## §0 Densidade
- **Mínima.** Só dois tipos de peça:
  1. **caixinha** com a pergunta, uma por pergunta respondida (a ref tem 2 em 52 s: 0,0–5,0 s e 19,9–24,4 s);
  2. **flash branco** nas trocas (saída da caixinha e trocas de plano; a ref tem 5 em 52 s: 5,0 · 10,3 · 24,4 · 28,8 · 46,2 s).
- Fora disso, só a legenda. Nada de cards, telas cheias, tela dividida ou ênfase.

## §1 Caixinha (palco `caixinha`, sobreposição com alfa)
- Igual à caixinha de perguntas do Instagram (medida na ref, quadro 1080×1920):
  - largura **750 px**, centrada (x 165–915); topo em **y ≈ 100**; cantos **~28 px**;
  - faixa de cima **#262626**, **108 px** de altura, "Faça uma pergunta" centrado, Helvetica Neue Bold **37 px** (ref ~30; Johann pediu maior em 25/11), branco a 85%;
  - corpo **branco**, pergunta em preto, Helvetica Neue Bold **50 px** (ref ~54; Johann pediu um pouco menor em 25/11), alinhada à esquerda, margem de **50 px**, entrelinha ~1,1; 1 a 4 linhas (altura total ~370 px com 3 linhas).
- **Duração:** do começo da resposta até ~4–5 s depois (ref: 5,0 s e 4,5 s), saindo num **flash**. A pergunta fica tempo suficiente para ler (≥ 0,4 s + 0,25 s por palavra).
- **Entrada (chicote):** a caixinha chega da direita com desfoque horizontal forte em ~4 quadros (x +300 → 0, `filter: blur(18px)` → 0, `expo.out`, 0,13 s), junto com o desfoque horizontal da câmera — flag `"whip": true` no item (o `montar.py` borra a câmera só na horizontal de 0,12 s antes a 0,10 s depois do início). Na 1ª pergunta, se o vídeo abre com ela, a caixinha já está lá no quadro 0 (sem chicote).
- **Saída:** some **dentro do flash**, no quadro de pico (não desliza).

## §2 Flash branco (palco `flash`, no mesmo render de motion)
- Tela cheia branca sobre tudo (câmera, caixinha, legenda fica por baixo), **~0,3 s**: sobe em 3 quadros (0 → 100%, `power2.in`), fica branco 2–4 quadros, cai em 3 quadros (`power2.out`). Medido na ref: 4,83→5,13 s e 28,73→29,03 s (brilho médio 132 → 245–254 → 135).
- O corte (troca de plano ou fim da caixinha) cai no **pico** do flash, escondido.
- Onde: (a) saída de cada caixinha; (b) troca de plano aberto ↔ fechado (ver `estilo-camera.md`). Ref: ~1 flash a cada 10 s; não colar dois a menos de ~4 s.

## §6 Texto
- A pergunta aparece inteira de uma vez (como no Instagram), sem palavra a palavra.

## §9 Sobre o apresentador
- Legenda padrão (uma palavra, Helvetica Neue Bold branca, minúscula, pop), no peito, **y 1000** (na ref ~1020). Some só durante o flash (fica por baixo do branco).
- Enquanto a caixinha está na tela, a legenda continua normal (a ref mostra a legenda junto com a caixinha a partir de ~5 s).
