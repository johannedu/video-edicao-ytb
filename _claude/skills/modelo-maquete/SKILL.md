---
name: modelo-maquete
description: "Edita qualquer vídeo de uma pessoa falando para a câmera no estilo Maquete: a explicação vira uma maquete de mesa em papel creme, com casinha de papel de telhado marinho, peões de madeira torneada no lugar das pessoas, chave e alianças douradas, e um documento cujas linhas numeradas ganham o ✓ e o nome quando cada item é dito; um “Espera.” congela tudo no ar, o risco vira rachadura e a proteção vira um anel de latão. A pessoa fica numa moldura de cantos arredondados com o fundo natural, rosto no centro, legenda de frase inteira numa linha e efeitos sonoros discretos. Traz o manual completo para a IA transformar qualquer explicação (regras, cláusulas, critérios, requisitos, direitos, finanças, cripto, carreira, relacionamento) em cenas 3D animadas, com paleta, materiais, câmera, ferramentas e passo a passo do zero ao MP4 vertical 1080×1920. Use quando pedirem estilo maquete, vídeo de advogado, contador ou consultor, explicar regras ou um checklist com autoridade. Tem virada de figurino opcional."
---

# Modelo Maquete

A explicação inteira vira uma **maquete de mesa**: papel creme, tinta marinho, nogueira e um único acento de **latão**. As pessoas são **peões de madeira torneada** (sem rosto), os bens são **maquetes de papel** (uma casinha de telhado marinho, um carro, uma loja, uma pilha de moedas), e um **documento** com títulos em versal espaçada e um selo de latão mostra a lista que a pessoa vai dizer: **cada linha numerada fica vazia e ganha o nome e o ✓ no instante em que o item é dito**. O "Espera." congela tudo no ar com um traço de pausa; o risco vira rachadura fina; a proteção vira um anel de latão. A pessoa fica numa **moldura de cantos arredondados** embaixo, com o fundo natural e o rosto no centro; a maquete fica em cima. No fim, a explicação **toma a tela inteira** com uma frase-lição em tipografia editorial e o documento selado.

**Este modelo é um estilo, não um assunto.** O exemplo é de um advogado explicando as três cláusulas da doação de uma casa; o vídeo do usuário pode ser sobre qualquer tema que tenha regras, critérios ou passos (finanças, cripto, saúde, carreira, relacionamento, história, aulas). O exemplo (`references/exemplo/`) mostra o **nível** e a **lógica**: não copie o assunto, as peças ou as frases. Aqui **não há template pronto**: você constrói a edição seguindo `references/manual.md`.

## O nível que este modelo exige

- **Cada item que a pessoa nomeia vira uma linha do documento** (nome escrito a caneta + ✓ marinho) **e uma cena na mesa** com peões e maquetes de papel, na palavra exata.
- **Um mundo só**: uma mesa de papel, uma luz, uma câmera que passeia por ela (documento à esquerda, diorama à direita) sem cortes.
- **Peças sem rosto e sem marca**: peões de madeira, casinha de papel, chave e alianças de latão; risco = rachadura, proteção = anel ou escudo, divisão = linha tracejada que contorna o que está protegido.
- **"Espera."** (a virada de atenção): tudo congela no ar, as cores caem 50% e um traço de caneta (‖) marca a pausa.
- **Texto mínimo**: nomes de 1 a 3 palavras no documento; **número só se for falado**; sem dado, modo ilustrativo.
- **Fecho editorial**: a explicação toma a tela com a frase-lição em duas linhas (Sora 800) e o documento selado.
- **Moldura premium, legenda de frase inteira numa linha, SFX tonais e esparsos** gerados por você, áudio em −14 LUFS.

Leia **[references/manual.md](references/manual.md)** antes de escrever qualquer código: ele tem a lógica, os números, as ferramentas e os trechos de código.

## Antes de começar

1. **Ambiente.** Roda **no computador** do usuário (Claude Code, app do Claude com terminal, ou Codex). Precisa de Node 18+, ~3,5 GB livres, internet na primeira vez (whisper e modelo de transcrição, 1,6 GB; navegador de render, 100 MB) e **placa de vídeo** (3D em WebGL). Se você **não consegue rodar comandos** (ChatGPT ou Claude no navegador, sem terminal), **pare e explique**; não entregue versão simplificada.
2. **Carregue a skill do Remotion** (`remotion-best-practices`; se não houver, `npx skills add remotion-dev/skills`).
3. Pergunte **uma vez** (e siga sem a resposta se o usuário não souber): o **nome e a área** de quem fala, para a tarja do gancho (ex.: "Rafael Moura / explica / FINANCIAMENTO"); um **selo** opcional (ex.: "conteúdo informativo"); se existe o **vídeo da virada** (a mesma gravação com a roupa trocada por IA de vídeo; opcional). Os números e dados vêm **da fala**: não pergunte o que ele não disse e não ponha na tela o que não foi dito.

## Passo a passo (do zero ao MP4)

### 1. Instalar as ferramentas
Siga `references/manual.md`, parte (c): Node 18+, compilador (no Mac, `xcode-select --install`), projeto em pasta **fora** de nuvem, `npm i` do Remotion 4.0.527 + `three@0.186.1` + `@react-three/fiber@9.8.1` + `@remotion/three`, `npx skills add remotion-dev/skills`, whisper pelo `@remotion/install-whisper-cpp`, ffmpeg do Remotion, rastreio do rosto. Confira cada comando antes de seguir.

### 2. Preparar o vídeo
- **Vertical 1080×1920, 30 fps** (`npx remotion ffmpeg ... scale/crop/fps=30` → `public/cut.mp4`). Se o rosto não estiver no eixo, recorte centrado nele.
- **Cortes só onde não há conteúdo**: começo, fim e tentativas repetidas. **Se a pessoa gravou o corpo em sequência, não corte o corpo** (as pausas ficam).
- Transcreva com **tempo por palavra** (`public/palavras.json`, `[{w, s, e}]`) e gere o **rastreio do rosto** (`public/rosto.json`).

### 3. Mapa editorial (escreva ANTES de codar)
Faça `plano.md`: cada **frase** vira uma linha com o **papel** (gancho, problema, atenção, partes, item, risco, certo, conclusão), a **peça na mesa** (quem é peão, qual bem vira maquete), a **linha do documento** que ela preenche, a **palavra-gatilho** (`em`), o SFX e o plano de câmera. Defina o **título do documento** (campo livre: "ESCRITURA", "CRITÉRIOS", "COMBINADOS", "PLANO"...) e os **rótulos das linhas** (1–3 palavras cada, exatamente o que a pessoa diz). Use a tabela "ideia abstrata → objeto" do manual. Sem dados na fala, modo ilustrativo.

### 4. Construir
Na ordem do manual: **moldura** e rastreio do rosto → **legenda** → **mesa 3D** (papel, luz, câmera única, peões, casinha, documento em textura de canvas) → as cenas, uma por frase, com `wordT` encadeado e o preenchimento do documento (nome + ✓) → o **"Espera."** (congelar) → **virada** (linha de luz) e **tela cheia** (o palco cresce em 0,6 s) com a frase-lição → **SFX** gerados com `gerar.sh`. Confira com `npx remotion still ... --gl=angle` nos momentos-chave (gancho, virada, uma cena de cada papel, tela cheia): **no máximo 2 rodadas de stills**, e só então renderize.

### 5. Renderizar e masterizar
`npx remotion render ... --gl=angle --color-space=bt709` e a masterização em **−14 LUFS, pico ≤ −1,5 dBTP** (manual, parte c). Entregue o MP4 vertical 1080×1920 em BT.709. Confira o tamanho e a data do arquivo depois de renderizar (nunca entregue um MP4 antigo).

## Regras de qualidade (todas valem)

- **Nada parado mais de ~2,5 s**: algo muda a cada 1,5–2,5 s; a câmera nunca para de vez.
- **Número na tela só se foi falado**, do jeito que foi dito. Sem dado: modo ilustrativo (etiqueta "ilustrativo").
- **Sem marcas reais**, sem logo. Na tela **nunca** o nome da ferramenta (Remotion, a IA de vídeo, "Claude"), nem "Dr.", número de conselho ou preço de serviço.
- **Texto legível no celular**: rótulo ≥ 28 px, título ≥ 64 px, tarja com nome ≥ 34 px; **nada colado na borda** (margem ≥ 64 px) e **nada essencial abaixo de y 1540**.
- **Legenda**: frase inteira, uma linha, Sora 800 ~52 px branca com contorno preto, ≤ 800 px, na linha do peito.
- **Saúde e jurídico**: conteúdo informativo, sem conselho individual.
- **Sem música de batida**; trilha só se o usuário mandar e bem baixa.

## Referências

- `references/manual.md`: **o manual** (lógica explicação → 3D, estilo da animação, ferramentas, moldura, legenda, efeitos sonoros, virada de figurino).
- `references/estilo.md`: resumo visual de uma página (paleta, fontes, materiais, câmera, ritmo, o que nunca fazer).
- `references/exemplo/`: `exemplo.mp4` (o nível de referência, 720×1280), `quadros.jpg` (12 quadros com a frase falada) e `roteiro-cenas.md` (tempo → frase → o que aparece e o SFX). **É referência de nível e de lógica, não para copiar o assunto.**
