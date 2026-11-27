# Catálogo de assets

Banco de peças para **qualquer modelo de edição** (padrão, minimalista, reel, narrador, maquete, animação 3D…). Analisado em 25/11/2026.
Cada item tem uma folha de miniaturas em [`_catalogo/`](_catalogo/). Olhe a folha antes de escolher.

## Como usar (vale para tudo)

**Linhas: prontas para usar.** São `.mov` com transparência e entram direto por cima do vídeo.

**Animações (EditAssets), letterings e ambientações são projetos do CapCut** (pacote "EditAssets / Edit Class", do Professor Neto). Nosso fluxo (HyperFrames / Remotion / ffmpeg) não abre projeto do CapCut. Então eles servem de três jeitos:

1. **Referência de movimento.** Abrir no CapCut (instruções em `LEIA PRIMEIRO.txt`), ver o timing e recriar a ideia no HyperFrames, no estilo do perfil.
2. **Peças soltas.** Os recortes PNG (fundo transparente), fundos e fontes ficam em `PROJETO\<nome>\Resources\editclass_midias\`. Dá para usar direto.
3. **Elementos animados com transparência.** Em `Resources\combination\` ficam pares `xxx.mp4` + `xxx.mp4.alpha.mp4`: o segundo arquivo é a máscara (preto e branco) do primeiro. Para usar, junte com ffmpeg (`alphamerge`). Os nomes são códigos, então veja antes qual é qual.

**Cuidado com direitos (não publicar sem trocar):**
- Músicas de artistas: Travis Scott, Tame Impala, Sematary, Doja e as `trilha.MP3` de origem desconhecida. Use a nossa pasta `musicas/`.
- Marcas e personagens: Nike, Pepsi, Starbucks, McDonald's, Gucci, Sony, Amazon, Motorola, Breaking Bad, Zootopia, logo do CapCut, logos do Google e da Meta. Logo de ferramenta (WhatsApp, Drive) para ilustrar uso pode; personagem e marca de terceiro como enfeite, não.
- Vídeos de outros criadores dentro dos projetos (`RefJoão*.mp4`, `snaptik_*`, `SnapInsta-*`, `pindown.io`, `Linha 5 - @omarcosvianna.mov`), além do rosto e do perfil "netoeditor". São só referência; não aparecem no nosso vídeo.
- O símbolo **&** e o card "EDIT ASSETS" são a marca do pacote. Não usar.

Formato: todos os projetos são verticais 1080×1920 a 30 fps.

---

## Linhas — `linhas/` (prontas)

8 traços desenhados à mão, de branco para laranja, que se desenham em 2 s. Formato `.mov` (QuickTime RLE), **com transparência**, 2160×2160, 30 fps. Folha: `_catalogo/linhas-1a8.png`.

| Arquivo | Forma | Uso |
|---|---|---|
| Linha 1 | traço reto + laço para baixo | sublinhar palavra/título |
| Linha 2 | zigue-zague (3 traços) | ênfase forte, "riscar" |
| Linha 3 | traço + laço ondulado | sublinhado elegante |
| Linha 4 | círculo fechado (oval) | circular número, palavra, rosto |
| Linha 5 | oval aberto, maior | circular algo grande |
| Linha 6 | traço curto com gancho | sublinhado discreto |
| Linha 7 | "Z" rápido | ênfase curta e rápida |
| Linha 8 | traço longo + laço | sublinhar frase longa |

Dica: o laranja combina com as ambientações 2–4. Em perfil com outra cor, troque a cor no ffmpeg (`colorchannelmixer`/`hue`) mantendo a transparência.

## Ambientações — `ambientacoes/` (vídeos curtos de acento)

Cada uma tem um vídeo pronto em `VÍDEO\AMBIENTAÇÃO N.mp4` (HEVC 2160×3840, 30 fps, **sem transparência**) e o projeto do CapCut ao lado.

| # | Duração | O que é | Fundo / como compor |
|---|---|---|---|
| 1 | 0,77 s | círculo coral que se preenche como gráfico de pizza, com contorno vermelho | fundo creme, então serve como tela cheia ou recorte |
| 2 | 1,87 s | card de vidro escuro com brilho laranja/marrom (quase parado) | fundo preto: usar em modo `screen`/`lighten`, ou de base para texto |
| 3 | 1,0 s | anéis laranja concêntricos que expandem e somem (pulso, "ping") | fundo preto: modo `screen` |
| 4 | 0,67 s | bolhas laranja que crescem e se apagam | fundo preto: modo `screen` |

Uso: transição curta, marcar uma batida, destacar um número (ambientação 1 = porcentagem), chamar atenção para um ponto (3).

## Letterings — `letterings/` (títulos tipográficos, 5 s)

| Projeto | Visual | Fontes | Uso |
|---|---|---|---|
| 38 | vaso de cerâmica com estrela vermelha sobre fundo marrom-escuro (estilo pôster/colagem) + texto com brilho | Degular | abertura artística / tema "arte, criação" |
| 46 | céu em redemoinho sobre colina e mar; texto cursivo "Lost, You." | Playfair Italic + cursiva (`font.ttf`) | frase emocional, gancho poético |
| 48 | interior de basílica com luz entrando; "The Past" cursivo + "TO LOVE A LETTER" em caixa alta pequena | Degular Light/Medium + cursiva | frase de impacto, tom sóbrio/histórico (bom para o Narrador) |
| 49 | TV antiga com flores numa colina, céu azul com borboletas | Playfair SemiBold + Sora + cursiva | abertura leve, nostalgia |

Padrão comum: imagem de fundo gerada por IA e texto entrando palavra a palavra, misturando cursiva com caixa alta pequena. Para recriar: fundo `BG.png` do projeto + fontes da pasta `editclass_midias`.

## Animações — `animacoes/` (EditAssets, 8–20 s cada)

| Projeto | Estética | Peças reaproveitáveis | Quando usar |
|---|---|---|---|
| **Absorb** (13 s) | colagem editorial: preto, círculo vermelho, recortes P&B, pôster "OHH BABY" | homem com pedra na cabeça no computador, cérebro, Terra, câmeras de vigilância, homem sobre pedestal, QR, código de barras, barra de ferramentas do Photoshop, asterisco, fundos de pôster | estudar/absorver conhecimento, "the work", sobrecarga mental |
| **Ads** (17 s) | fundo preto com grade azul, ícones aparecendo, arcos vermelhos | ícones de WhatsApp, Messenger, Meta, Drive, pessoa, grupo, coração, balão, salvar, aperto de mão, proibido, olho, $, olhos 👀, card de notificação "Cliente" | anúncios, funil de mensagens, cliente chegando pelo WhatsApp |
| **Attention** (8 s) | escuro, luxo, sépia/dourado | notas de US$100, rachaduras/raízes, busto de Davi rachado, relógio de bolso dourado, moldura dourada, homem de braços erguidos, homem caindo, mockup de iPhone | atenção = dinheiro, tempo, rachar/quebrar |
| **Caveira** (12 s) | sépia escuro, serifa dourada grande "cliente Sumiu?" | aperto de mãos, chave dourada, nota de dólar, Benjamin Franklin, homem de terno, homem no computador, terno sem cabeça, caveira, máscara de pedra segurada | **advocacia/serviços**: cliente que some, confiança, risco |
| **Clock** (20 s) | tech escuro com brilhos azul, verde e vermelho; fonte Orbitron | card de dashboard "$4.987,00", app de relógio, ícone $ dourado, ✓ verde, ✗ vermelho, seta, aperto de mãos, linhas e pontos de conexão, fundos em degradê | tempo vs. dinheiro, métricas, faturamento, interface de app |
| **Computer** (17,5 s) | bancada do criador: cortiça, papel quadriculado, base de corte | quadro de cortiça com notas "Scrips / Strategy / Posting / Analytics", computador retrô, palco de teatro, lousa verde, foto com régua e caneta, pincelada amarela | processo de criação, planejamento de conteúdo, "bastidores" |
| **Ferramentas** (13 s) | preto com azul, órbitas, ícones 3D | ícones do Google (Docs, Sheets, Meet, Agenda, Drive), WhatsApp, funil azul, lupa, maleta, engrenagem, mãozinha clicando, cursor, toggle, link, seta, "103 acessos" | ferramentas, automação, funil, "clique aqui" |
| **Gap** (13,5 s) | preto e azul royal, chips brancos "STEP / BY" | círculo com etiquetas (Influence System, Client Management, Internal Tools, Automation), mockup de iPhone com site, homem no computador retrô, texturas preta e laranja | passo a passo, sistema/método, mostrar um site no celular |
| **Gerenic** (15 s) | preto com grade branca, textos azuis "WHAT YOU GET ISN'T A MOCKUP" | logos Nike, Pepsi, Starbucks, McDonald's (**não publicar**), cérebro, grade, mockups de perfil do Instagram, texturas escuras | marca forte vs. genérica, posicionamento, branding |
| **Grid** (13,5 s) | colagem de viagem e natureza, mapa-blueprint azul | selos e pôsteres de cidades (Coliseu, Paris, Cinque Terre, Madri, Valência, Córdoba, Segóvia), monstera, palmeira, vaso, sementes, cadeira na colina | grade de fotos, portfólio, "plantar e colher", viagem |
| **Nokia** (11 s) | flat lay de mesa (madeira, base de corte verde, notebook) | celular flip Motorola, despertador, sacolas (Sony, Gucci, Amazon — **marcas**), lupa dourada, ingresso, seta desenhada, texturas de madeira e jeans | antigo vs. novo, produto, "procurar", nostalgia |
| **Perfeccionismo** (14 s) | clássico/filosófico, mármore, céu | O Pensador, coluna grega, busto barbudo, mãos da Criação de Adão, Medusa, "Viajante sobre o mar de névoa", relógios | perfeccionismo, reflexão, tempo, mentalidade |
| **Product** (14 s) | tipografia editorial gigante (Tusker Grotesk), preto, branco e rosa, "WHY?" e "SELLING" | câmera DSLR, disco de vinil vermelho, olho recortado, cérebro, homem andando, homem no foco de luz, régua com mira, estrela laranja, etiqueta de preço | vender produto, "por quê?", lançamento |
| **Profissional** (15,5 s) | preto e branco minimalista, onda sonora verde, rosa | onda de áudio (GIF), ✓, emoji de dinheiro voando, emoji de som, cards brancos tipo app, linha pontilhada, texto "Profissional" | som/efeitos sonoros, virar profissional, oferta de produto |
| **Scale** (14 s) | preto com verde neon, serifa brilhante "difficult" | linha de batimento (ECG) verde, interrogações, corrente, papéis "Business Plan", + verde, ✗ verde, seta-cursor, lupa | dificuldade, escalar, "está vivo/morto", diagnóstico |

### Fontes encontradas nos projetos

Ficam em `Resources\editclass_midias\` de cada projeto. **Antes de usar em vídeo, copie para `fontes/`.** Hoje `fontes/` só tem Playfair, Inter, Creato, Apple Garamond e Helvetica.

- **Degular** (Light, Regular, Medium, Semibold, Bold, itálicos): a fonte "de texto" do pacote, presente em quase todos
- **Tusker Grotesk** (1600–5500): títulos condensados gigantes (Product, Perfeccionismo, Attention)
- **Playfair Display** (já temos): serifa de ênfase
- **Sora**, **Bricolage Grotesque**: sans modernas (Gap, Profissional, Ferramentas)
- **Orbitron**: tech/digital (Clock)
- **Bebas Neue**, **Cute Cat**: Computer
- `font.ttf` (letterings 46, 48, 49): cursiva sem nome

### Efeitos do CapCut que se repetem (para imitar no HyperFrames)

Glow, Blur, "B&W Comic 2" (P&B com contraste alto), "FPS Lag" (movimento travado), Wide Angle/Fisheye, Misaligned Glitch, Vignette e um filtro "Enhance/4K/8K" por cima. Quase tudo é montado em clipes compostos com keyframes de escala/posição. Não há máscaras nem transições prontas: o movimento vem de keyframe.

## Escolha rápida por intenção

- **Grifar/circular uma palavra** → Linhas (4/5 circulam; 1, 3, 8 sublinham; 2, 7 dão ênfase)
- **Marcar uma batida / transição curta** → Ambientação 3 ou 4
- **Mostrar porcentagem** → Ambientação 1
- **Frase de abertura bonita** → Lettering 46 / 48
- **Dinheiro, faturamento, métricas** → Clock, Attention, Caveira
- **Cliente, confiança, advocacia** → Caveira, Ads
- **Ferramentas, automação, funil** → Ferramentas, Ads, Gap
- **Mentalidade, reflexão** → Perfeccionismo, Absorb, Scale
- **Produto, venda** → Product, Nokia, Profissional
- **Processo, bastidores** → Computer, Gap
- **Portfólio, grade de imagens** → Grid
