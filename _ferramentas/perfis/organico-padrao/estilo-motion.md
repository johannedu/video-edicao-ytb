# Estilo de motion — organico-padrao

Origem: pedido de Johann em 19/11/2026. Parte do `padrao` (refs 1–4, `analises/sintese.md`) com uma **edição dopaminérgica** feita de tipografia: pouca animação pesada e muitos efeitos de palavra. Tendência, não regra.

## §0 Densidade
- **MUITO ALTA:** algo muda na tela a cada **~1,5–2 s** (troca de fonte, tamanho ou cor numa palavra, punch, tela de troca, chip). O alvo é a retenção.
- **Gancho obrigatório:** a **headline** (`.lq-headline`) aparece **no 1º segundo**, na faixa preta acima do especialista, em texto branco com palavra(s) em vermelho e 🚨/⚠️. Ela fica durante o gancho (~2,5–4 s) e sai seca para cima. Uma por vídeo, escrita sobre o assunto, curiosa e direta ("ENTENDA A PEGADINHA…", "… PROMETE!").
- Fechamento: CTA simples (caixa de comentário ou "Siga para mais") e logo, ambos no escuro.

## §1 Velocidade e §2 Curvas
- Como no `padrao`: entradas secas de 5–10 frames, `expo.out`/`power3.out`, saídas rápidas. Pops de palavra em 3–5 frames, com um overshoot leve (escala 1,15 → 1).

## §4 Troca de cena (três palcos)
1. Apresentador em tela cheia, com a legenda e as **palavras de impacto** (o palco principal, já que o vídeo é orgânico).
2. **Tela dividida:** painel **escuro quadriculado** em cima, apresentador embaixo. Usar pouco, só quando há uma explicação (lista, conta, comparação).
3. **Tela de troca em tela cheia:** fundo **escuro quadriculado iluminado** (`.lq-fundo-escuro`), frase curta palavra a palavra em **branco e dourado**, com a palavra-chave grande. Substitui as telas off-white e azul do `padrao`.
- Ênfase forte: apresentador desfocado com texto por cima, em branco e dourado.

## §5 Entradas e saídas
- Texto entra palavra a palavra, no tempo da fala. A palavra de impacto **bate** (pop de escala ou um flash curto) na hora em que é dita.

## §6 Texto vivo (o coração do orgânico)
- Escolher as **palavras que interessam ao público** (dinheiro, direito, prazo, números, datas, "pegadinha", "grátis", "perde", "13º", "feriado") e mudar nelas **a fonte, o tamanho e a cor**:
  - Creato Black **caixa alta dourada**, 1,4–1,8× o tamanho da legenda;
  - ou Garamond itálica dourada grande;
  - ou vermelho de alerta (palavras de risco), sem abusar.
- Números grandes em dourado com o gradiente (`.lq-dourado-grad`).
- Kicker em caixa alta dourada no topo das telas de troca.
- Nunca mais de uma palavra de impacto por bloco de legenda.

## §9 Sobre o apresentador
- **Legenda (regra para todos os estilos, 24/11):** a do minimalista — Helvetica Neue Bold branca, minúscula, uma palavra por tela com pop, sem pontuação; hook (1ª frase) e oferta ("40% off") em Playfair SemiBold Italic azul #0150F0 (`pecas/legenda.json`). Em y 1000 (tela dividida). A **palavra-chave continua dourada** (pedido 24/11); até 23/11 a base era a legenda do `padrao` (Creato Bold 60 px em y≈1040) e a palavra-chave dourada (Garamond itálica ou Creato Black caixa alta, maior), com brilho dourado. O resto fica branco, com brilho escuro.
- A headline fica acima da cabeça (topo, y≈250), sem cobrir o rosto.
- Nome ou logo que entra numa palavra fica ≥ 0,8 s na tela (como no `padrao`).
