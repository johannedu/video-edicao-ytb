# Estilo de motion — padrao

Origem: refs 1–4 analisadas em 18/11/2026 (`analises/sintese.md`). Tendência, não regra. Numeração igual à do ofício de motion.

## §0 Densidade
- ALTA (pedido 18/11): algo muda na tela a cada ~2–3 s; um movimento de animação a cada ~2,5–4 s (refs 1–4: 0,23–0,39/s).
- Gancho (0–3 s): animação já no primeiro segundo (refs 1–3 abrem com peça sob a legenda).
- Fechamento: CTA com peça de interface (caixa de comentário, botão "Saiba Mais →") e logo (refs 1–4).

## §1 Velocidade
- Entradas curtas e secas: 5–10 frames na maioria (mediana medida 5–10 fr, p25 3–6, p75 8–17), assentando sem arrastar. Peças pequenas ~5–6 fr; cards e painéis ~10–15 fr.

## §2 Curvas
- Desaceleração forte na chegada (família `expo.out`/`power3.out`); saídas mais rápidas que entradas. Overshoot leve só em ícones/pops. (Estimado pelo olho; medir com fluxo óptico se precisar.)

## §4 Troca de cena (três palcos)
1. Apresentador em tela cheia + legenda + peças pequenas de interface sob a legenda.
2. **Tela dividida**: painel em cima (off-white ou azul) com a explicação animada, apresentador embaixo (refs 1–4; "muito valioso" para a pessoa).
3. **Tela cheia de destaque**: azul texturizada (ref 1) ou off-white (refs 2–4), com texto escrito palavra a palavra e motion (calendário, chips, passos, gráfico).
- Ênfase forte: apresentador desfocado com texto por cima (ref 1).

## §5 Entradas e saídas
- Texto entra palavra a palavra, no tempo da fala. Peças de interface entram na palavra que nomeiam.

## §6 Texto vivo
- Telas de tipografia: frase em Creato com a palavra-chave em Garamond itálica azul; kicker em caixa alta bold azul no topo (ref 4: "CAPACIDADE PARA ATENDER" → "NINGUÉM").

## §9 Sobre o apresentador
- **Legenda (regra para todos os estilos, 24/11):** a do minimalista — Helvetica Neue Bold branca, minúscula, uma palavra por tela com pop, sem pontuação; hook (1ª frase) e oferta ("40% off") em Playfair SemiBold Italic azul #0150F0 (`pecas/legenda.json`). No padrao fica em y 1000 (a tela dividida termina em 960).
- Peças de interface logo abaixo da legenda, sem cobrir o rosto.
- (Até 23/11) legenda aprovada em 18/11: Creato Display Bold 60 px em y≈1040, palavra por palavra (a linha aparece a 45% e cada palavra acende quando é dita), **brilho azul-escuro** em vez de sombra preta (`0 0 26px rgba(12,32,90,.8)`) — lê bem sobre janela clara; palavra-chave em Garamond itálica ~1 a cada 2 blocos.
- **Assets reais:** onde a fala citar marca, ferramenta ou página, usar o logo, ícone ou print real (Johann gostou do logo do WhatsApp no isca-playbook-4773, 23/11): mais assets reais, menos ícone genérico.
- Nome ou logo que entra numa palavra fica ≥ 0,8 s na tela antes de sair; se o corte vem logo depois, esticar o item até o corte seguinte (18/11).
