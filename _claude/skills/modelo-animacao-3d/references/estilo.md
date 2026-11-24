# Estilo Animação 3D — uma página

**Mundo:** brinquedo low-poly, cores chapadas (`flatShading`), sem textura, sem realismo. Escala em metros, boneco adulto ~1,6 m com cabeça enorme (~1/3 da altura).
- Céu: gradiente HTML atrás do 3D. Dia `#6FBDEB → #D3ECF7` · tarde `#7E8FC9 → #F7C58F` · noite `#16213F → #38507F` · chuva `#77818E → #B4BCC5` (+ riscos de chuva) · interior creme.
- Chão: grama `#79C850`, asfalto `#5D6168` com faixa tracejada, calçada `#DCD6C8`, piso de tábuas `#C98A55`.
- Construções: casas creme de telhado vermelho `#C8472F`, fachadas de cor sólida com placa de texto (ADVOCACIA, FARMÁCIA, MERCADINHO), prédios pastel ao fundo com faixas de janela, árvores de icosaedro verde.
- Bonecos: camisa de cor forte (verde-limão, laranja, azul…), calça marinho, tênis branco; advogado = terno marinho, camisa branca e gravata vermelha; idosa = cabelo grisalho; criança = escala 0,7. Olhos de ponto com brilho, bochecha rosada, piscam.
- A passagem do tempo aparece no céu (dia → tarde → noite) e na luz das janelas.

**HUD (por cima do 3D):** branco `#FFFFFF`, contorno preto `#121212` de 5–6 px, cantos bem redondos, sombra dura (`0 10px 0 rgba(0,0,0,.22)`), entrada com **pop** (0 → 1,08 → 1 em 0,32 s).
- Placar no topo central: faixa preta "HORA" + número enorme (vira quando muda) + pílula "DIA 1 · 6h".
- Selo do criador no alto à direita: foto redonda + @perfil.
- Progresso "🎒 3/7" à direita, pula quando sobe, fica verde no fim.
- Etiqueta: pílula branca com bolinha (vermelha = problema, verde = resolvido, azul = neutro), versal.
- Palavra-chave: versal **amarela `#FFD21F`** gigante (96–120 px), contorno preto grosso e sombra; nomeia a solução ("COMIDA", "PERFIL DA EMPRESA").
- Cartões: branco de contorno grosso, faixa de título colorida opcional (ALERTA laranja, KIT vermelho, mensagem verde); telas de app genéricas, dados borrados (●●●●), "exemplo ilustrativo".
- Balões de fala/pensamento sobre o boneco ("1h?", "???", "CUIDA DO MEU CASO?" com a 2ª linha azul).
- Fecho: checklist com o título em faixa vermelha e os itens entrando um a um.

**Legenda:** Creato Display Black 96 px, branca, contorno preto 16 px + sombra, blocos de 1–3 palavras (quebra na pontuação, ≤ 16 caracteres), pop a cada bloco. Fica no **espaço vazio** da cena (y 1100–1500), nunca sobre um cartão. Palavras-chave em amarelo.

**Câmera:** perspectiva (fov ~42°), 3/4 de cima (pitch 8–16°). Dentro da cena: de → para com ease-in-out (aproxima, gira 10–20° ou corre de lado) + respiração de ~1°. Entre cenas: corte seco. Planos: geral do lugar (20–36 m), médio do boneco (6–9 m), close de rosto/objeto (3–5 m).

**Ritmo:** corte a cada 2–4 s (uma frase); algo muda a cada ~1,5 s; o HUD entra na palavra.

**Som:** tique no placar, pop no HUD, baque no problema, acerto na solução/progresso, notificação em telas de celular, whoosh em troca grande. Volumes 0,3–0,55; voz em −14 LUFS.

**Nunca:** gente real, logo real, realismo/texturas, texto pequeno, título em cima do placar, cena parada, números inventados sem "exemplo ilustrativo", promessa de resultado no jurídico.
