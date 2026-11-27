# Identidade — minimalista (Laquila)

Origem: refs 02–05 analisadas em 19/11/2026 (`analises/sintese.md`). Cores medidas na ref 03. Tendência, não regra.
Em uma linha: **apresentador limpo, câmera parada, uma tela branca com palavra a palavra e cards escuros empilhando.**

## Cores
- Fundo da tela branca: **#FFFFFF** puro (medido; não é off-white).
- Texto na tela branca: azul-marinho **#0E3A60** (medido).
- Cards: azul-marinho escuro **#042440** com degradê leve para **#0B3358** (medido #042440 na ref 03).
- Detalhe: dourado discreto **#C9A45C** só no contorno dos ícones dos cards (estimado pelo olho, refs 03–05).
- Texto dentro do card: branco (título) e branco a 60% (descrição).
- Legenda sobre o vídeo: branca.

## Fontes (arquivos em `C:\Users\deuse\OneDrive\Documentos\edicao-video-ytb\fontes\`)
- **Creato Display** em tudo, menos na legenda: Bold na tela branca e nos títulos dos cards; Regular na descrição dos cards.
- **Legenda: Inter** (variável, `Inter-VariableFont_opsz,wght.ttf`) peso 600, `letter-spacing: -0.02em` (pedido de Johann em 19/11; ele aceita 500–600).
- Tela branca: Bold com letras apertadas (`letter-spacing: -0.03em`), parecida com a sans das refs. **Suposição de 19/11:** as refs usam uma sans tipo Helvetica/Inter; Johann não mandou a fonte exata, então ficou a Creato. Trocar aqui se ele mandar outra.
- **Sem serifada.** Nada de Apple Garamond neste perfil.

## Material
- Plano. Card com cantos arredondados (~22 px), degradê leve, sombra suave só para separar do branco.
- Ícone do card: quadrado arredondado pequeno à esquerda, com traço fino dourado e ícone de linha (Lucide/Tabler).
- Sem textura, quadriculado, luz, vidro ou 3D. **Exceção (26/11, Johann):** o hook usa o fundo preto quadriculado com luz azul suave e Johann recortado (ver `estilo-motion.md` §0). (A ref 02 usa cards de "vidro" azul e dourado: fica como variação rara, ver `catalogo.md`.)

## Vídeo
- Manter a cor da gravação do iPhone, sem correção nem LUT (mesma regra do `padrao`).

## Logo
- `marca/logo_500_branco_sem_fundo.png` (o mesmo do `padrao`). **As refs não usam logo:** usar só se o briefing pedir, pequeno, no fim. Na tela branca, recolorir para #0E3A60. **Suposição de 19/11:** o perfil é da Laquila; confirmar com Johann.

## Marca
- Sempre **Laquila** nas telas e na legenda. A transcrição escreve "lakela", "lacla", "lakla": corrigir no texto das telas (mapa/motion) e conferir antes do render (4621 e 4628, 23/11).

## Nunca
- Peça de interface, card ou ícone **sobre o apresentador**: todo o motion fica na tela branca.
- Azul vivo #0150F0, off-white, brilho em texto, serifada itálica, tela dividida, apresentador desfocado: isso é do `padrao`.
  - **Exceção (23/11, aprovada por Johann):** o hook (1ª frase) e o "40% off" da oferta usam Playfair Display SemiBold Italic, minúscula, no azul #0150F0 (era #245FDE até 23/11; `pecas/legenda.json` → `estilos`). Fora desses dois pontos, vale a regra. Desde 24/11 esta legenda é a regra de todos os estilos.
- Mais de uma cor de destaque. Animação que enfeita sem explicar.
