# Estilo de motion — organico

Origem: pedido de Johann em 19/11/2026, a partir do `minimalista`. Tendência, não regra. Numeração igual à do ofício de motion.

## §0 Densidade
- **MÉDIA, puxada pela palavra.** O vídeo é orgânico: o que prende é a **headline**, a **palavra-chave da legenda** (dourada, maior, outra fonte), o **punch da câmera** e o **som**. Animação grande só na tela preta.
- **Headline (obrigatória):** aparece no **primeiro quadro** e fica no gancho (até o fim da primeira ideia, ~3–6 s); **volta no CTA** do fim até o último quadro (Johann, 19/11).
- **Tela preta quadriculada:** **uma** por vídeo (duas acima de 60 s), de 6–14 s, no trecho que lista ou explica (como a tela branca do minimalista).
- **Palavras-chave na legenda:** ~1 a cada 2–4 s de fala; só palavras que interessam diretamente ao público (dinheiro, direito, prazo, número, "proibido", "de graça", o nome da pegadinha). Nunca duas seguidas.

## §1 Headline
- Caixa preta no alto, **acima da cabeça** do especialista (topo da caixa em y≈300, fora da área da interface do Instagram), largura até 960 px, centralizada.
- Texto: Creato Black, caixa alta, branco, 2–3 linhas, ~58 px; **1 a 3 palavras em vermelho #FF2B2B** (o choque: "PEGADINHA", "PROMETE", "13º SALÁRIO"); começa com 🚨 (ou 🚨💰, ⚠️).
- Tom de notícia, sobre o assunto do vídeo: "🚨 ENTENDA A PEGADINHA NA ESCALA 5x2!", "🚨💰 NOVEMBRO PROMETE, TRABALHADOR!". O Claude propõe no mapa; Johann aprova.
- Entrada: já visível no quadro 0, com **pop** (escala 0,85 → 1,04 → 1 em 6 quadros). A sirene pisca (escala 1 → 1,18 → 1, a cada ~0,8 s).
- Saída do gancho: sobe e some em 5 quadros (`power3.in`), no corte. Volta no CTA com o mesmo pop.
- A legenda continua no peito, sem conflito com a headline.

## §2 Legenda (palavra-chave)
- Uma palavra por tela, Helvetica Neue Bold branca, com pop (igual ao minimalista).
- **Palavra-chave:** Creato Display Black, **dourada #E2B862**, **1,4×**, CAIXA ALTA, com brilho dourado leve e sombra preta. Mesmo pop, um pouco mais forte (até 1,22).
- Configuração em `pecas/legenda.json` (`chave`); a escolha das palavras fica no campo `chave` de cada bloco (`legendas.json`).

## §3 Curvas
- Pops: `power2.out` até o pico e `sine.inOut` para assentar. Card: `expo.out`, sem overshoot, com desfoque de movimento.

## §4 Troca de cena (dois palcos)
1. **Apresentador** em tela cheia: legenda, headline (gancho e CTA) e câmera com punch (`estilo-camera.md`).
2. **Tela preta quadriculada iluminada** (no lugar da tela branca do minimalista, mesmo script `motion_branca.py` e mesmas fases):
   - **fase palavra:** uma palavra por vez, no centro, **branca**, Creato Bold ~80 px; a palavra-chave da frase em **dourado** e maior;
   - **fase lista:** cards azul-marinho com borda dourada, que sobem e empilham na palavra que dá nome a eles; a palavra falada fica embaixo da pilha, branca.
- Transição: **flash de negativo** do minimalista (2 quadros pretos na entrada, inversão na saída).

## §5 Texto vivo
- Palavra a palavra literal na tela preta; card com título em caixa alta e uma linha curta de descrição.

## §9 Sobre o apresentador
- **Permitido** (diferente do minimalista): headline e palavra-chave colorida na legenda. Nada de cards, ícones ou tela dividida sobre o apresentador.
