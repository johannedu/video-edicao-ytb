# Manual do kit Animação 3D (Remotion 4.0.527 + three 0.186.1 + @react-three/fiber 9.8.1)

O projeto em `assets/template/` já renderiza a demo. Um vídeo novo = trocar `public/narracao.wav`, `public/palavras.json` e reescrever `src/plano.tsx`. Só mexa no kit para **acrescentar** peças/poses (e traga a melhoria de volta para o template da skill).

## Arquivos
| arquivo | o que é |
|---|---|
| `src/plano.tsx` | **o vídeo**: tempos `T`, `CENAS`, `HUD_FIXO`, `SONS`, `DESTAQUES`, `LEGENDA_OCULTA`, `NARRACAO` |
| `src/tempo.ts` | `wordT('palavra', nª, depoisDe)`, `fraseT('hora doze')`, `prog`, `pop`, `sai`, easings |
| `src/tema.ts` | paleta (`C`), peles, camisas, céus (`CEUS`), fonte |
| `src/kit/Boneco.tsx` | o boneco (roupas, penteados, poses, caminhada, piscar) |
| `src/kit/Cenario.tsx` | peças: `Chao`, `Rua`, `Arvore`, `Arbusto`, `Nuvem`, `Predio`, `Cidade`, `Casa`, `Fachada`, `Poste`, `Torre`, `Sala`, `Kit`, `PinMapa`, `Mesa`, `Estante`, e `useTextura` (texto/tela em canvas) |
| `src/kit/Palco.tsx` | canvas 3D, luz por céu, névoa, câmera (`Plano`, `Movimento`) |
| `src/hud/Hud.tsx` | `Pop` (envelope de entrada), `Etiqueta`, `Titulo`, `Cartao`, `Balao`, `Ilustrativo`, `Contador`, `Progresso`, `Selo`, `Checklist`, `Chuva` |
| `src/hud/Legenda.tsx` | blocos de 1–3 palavras com pop |
| `scripts/palavras.py` | Scribe → `public/palavras.json` |
| `scripts/stills.mjs` / `render.mjs` | prévia em folha / render + −14 LUFS |

## Uma cena
```tsx
{ em: T.h4, ceu: 'interior', legendaY: 1250,
  camera: {de: {alvo: [0, 1.2, 0], dist: 9, yaw: -10, pitch: 12}, para: {alvo: [0.4, 1.3, 0], dist: 7, yaw: 8, pitch: 10}},
  mundo: (t) => (<>
    <Chao /><Sala luz />
    <Boneco t={t} camisa="#8EDB3C" pos={[0.5, 0.1, 0.6]} rot={-20} gestos={[{t: 0, pose: 'parado'}, {t: T.estragar, pose: 'preocupado'}]} />
  </>),
  hud: (t) => <Pop t={t} em={T.fechada} x={540} y={620}><Etiqueta texto="Fechada" cor={C.azul} /></Pop>,
}
```
- A cena vai de `em` até o `em` da próxima. Comece cada cena **na primeira palavra da frase** (ou no "Hora X").
- `mundo(t)` e `hud(t)` recebem o tempo global em segundos; use os `T` da fala para tudo (gesto, caminhada, pop).
- Cenas que se repetem (a sala, a rua) viram funções reaproveitadas (veja `sala()` e `ruaNoite` na demo): o lugar fica igual, a câmera muda.

## Câmera (`Movimento`)
- `alvo` é o ponto olhado; `dist` em metros; `yaw` gira em volta (0 = de frente, + = da direita); `pitch` é a altura do olhar. `fov` padrão 42.
- **O tamanho na tela depende da distância**: tela vertical tem pouca largura (a 9 m cabem ~6 m de largura). Plano geral de fachada: 20–24 m; rua com 3 fachadas: 34–36 m; boneco de corpo inteiro: 6–9 m; rosto: 3,5–4,5 m.
- **Para descer o boneco na tela** (abrir espaço para cartão no alto), suba o `alvo` (y 2–2,3) em vez de afastar.
- Movimento padrão: aproxima 15–25 % e gira 10–20° na cena toda. `a`/`b` restringem o movimento a um trecho (ex.: chicote rápido na palavra).

## Boneco
`<Boneco t={t} camisa calca pele cabelo roupa="camiseta|terno|vestido" penteado="curto|coque|careca|grisalho|longo" escala={0.7} pos rot gestos anda segurando="celular|maleta" semente />`
- Poses: `parado`, `acena`, `comemora`, `pensa`, `coca` (coça a cabeça), `aponta`, `segura` (braços à frente), `preocupado`, `celular`, `bracos-abertos`. Troca suave em 0,25 s. `acena` e `comemora` já se mexem sozinhos.
- Caminhada: `anda={{de: [x, z], para: [x, z], a: T.x, b: T.y}}` (vira na direção do passo).
- Mesma pessoa no vídeo todo = mesmo objeto de props (`const cliente = {...}`) espalhado nas cenas.
- `semente` diferente para cada boneco (o piscar e a respiração não ficam sincronizados).
- Pose nova: acrescente em `POSES` (ângulos em radianos: braço `[para frente (−), abertura]`).

## Peças novas (o jeito do kit)
Use só caixas (`boxGeometry`), prismas (`ExtrudeGeometry` de um `Shape`), cilindros de 6–8 lados, cones e icosaedros de detalhe 0–1, com `mat('#cor')`. Texto e telas (placa, celular, tela de app) com `useTextura((g, w, h) => {...})` num `planeGeometry` com `meshBasicMaterial`. Exemplos que valem criar quando o tema pedir: geladeira, celular grande com bateria, rádio, caixa d'água, carro/caminhão, balcão de loja, maquininha, QR code, placa de rua.
- Objeto que faz fade: crie um material só dele (o `mat()` é compartilhado por cor).
- Ícones grandes de UI (bateria 20 %, "sem sinal", calendário, estrelas) ficam no **HUD** como cartão, não no 3D.

## HUD
- Tudo dentro de `<Pop t em ate? x y>` (centro do elemento em x/y; `ate` faz sair).
- Ordem vertical segura: placar 200–480 · títulos/cartões 520–1050 · legenda 1100–1500 · progresso ~1370 à direita · nada essencial abaixo de 1600.
- `Contador` com `marcos=[{t, valor: '04', sub: 'DIA 1 · 10h'}]`; `Progresso` com `marcos=[t1, t2…]` e `total`; `Selo perfil="@..."` precisa de `public/avatar.png`.
- `Checklist` no fecho: itens com `em` na palavra (ou em sequência de 0,15 s) e `destaque` no que a pessoa mais esquece.

## Legenda
- Automática a partir de `palavras.json`. Por cena, `legendaY` põe no espaço vazio. `LEGENDA_OCULTA=[[a, b]]` esconde quando um título grande já diz a frase.
- `DESTAQUES`: palavras em amarelo. Cuidado com palavras comuns ("um", "a"): pintam todas as ocorrências.

## Sons (`SONS`)
`{t, arq, vol, dur}` com arquivos em `public/sfx/` (ver `LEIA.txt`): `tique` (placar), `pop` (HUD), `baque` (problema), `acerto` (solução/progresso), `notificacao` (celular/app), `whoosh` (troca grande). Mais sons em `sfx/` do repositório (`_ferramentas/sfx_catalogo.json`). Um som por evento, nunca dois no mesmo quadro.

## Render e conferência
- `node scripts/stills.mjs 1.5 4 7 …` → `out/stills/folha.jpg` (precisa de `ffmpeg` completo no PATH para a folha).
- `node scripts/render.mjs` → `out/bruto.mp4` + `out/final.mp4` (−14 LUFS, pico ≤ −1,5). `--so-master` refaz só o áudio.
- Confira duração, data e loudness do `final.mp4` (`ffmpeg -i out/final.mp4 -af ebur128=peak=true -f null -`).

## Armadilhas (já aconteceram)
- **Projeto no OneDrive** trava o `node_modules`: sempre em `C:\Users\deuse\Videos\`.
- **npm 11 bloqueia `install-scripts`** (aviso do esbuild): pode ignorar, o render funciona.
- **ffmpeg do Remotion não tem `xstack`** e não imprime a medição do `loudnorm`: os scripts usam o `ffmpeg` do PATH para isso.
- **Câmera perto demais** na primeira versão: fachada virava só a placa. Comece com as distâncias da tabela acima.
- **Título em cima do placar**: títulos/cartões a partir de y ~520.
- **Fonte em textura 3D** só depois de carregada: o `Edicao` só monta a cena quando as fontes estão prontas (não tire isso).
- **"PCFSoftShadowMap has been removed"** no log é só aviso do three 0.186.
- **`wordT` não diferencia maiúscula**: `wordT('Seu')` pega o primeiro "seu" do vídeo ("seu anúncio"), não o "Seu" do CTA. Sempre passe `depoisDe` (a palavra anterior) para palavras comuns; uma cena com `em` cedo demais engole todas as seguintes (recesso, 24/11).
- **Voz pela ElevenLabs**: a chave precisa de Text to Speech + Voices (leitura). **Voz padrão: Matheus - Friendly and Energetic** (`36rVQA1AOIPwpA3Hg1tC`, biblioteca da ElevenLabs; leve, com pausas). A clonada "EDUARDO LAQUILA" ainda NÃO está boa para uso (Johann, 24/11). `python scripts/voz_eleven.py work/narracao.txt` gera tudo. Use `/with-timestamps` com `output_format=mp3_44100_128` (192 só no plano Creator) e converta o alinhamento por caractere em palavras: dispensa o Scribe. Números por extenso no texto ("vinte e seis") para a leitura sair certa.
- **Peças acrescentadas no recesso**: `Fachada` com `porta` (porta de aço descendo, 0→1) e `luz` (vitrine acesa), `Pinheiro`, `CaixaPapelao`; HUD `Busca` (digitando), `Leilao` (lances somem), `Agenda` (dias marcando).
- **Johann pode mandar o mp3 pronto da ElevenLabs** (gerado no site, com as pausas dele): aí transcreva no Scribe (`transcrever.py` + `scripts/palavras.py`). O Scribe devolve números em algarismo ("dia 26", "20"): escreva `fraseT('dia 26')`, `wordT('20')`. A versão do site saiu 40% mais longa (64 s) que a da API (46 s) com o mesmo texto: as cenas se ajustam sozinhas porque tudo está preso às palavras.
- O número pode vir escrito por extenso ou em algarismo na transcrição ("doze" vs "12"): confira `palavras.json` antes de escrever `wordT`.
- **Peças acrescentadas na gestante (25/11)**: `Boneco` com `gravida={0..1}` (barriga), `colo="bebe"` (com a pose `segura`), `segurando="teste"`; `Bebe` (exportado do Boneco); `Escudo` (bolha de proteção, `k` com `pop`), `Berco`, `Notas` (pilha de dinheiro que cresce). HUD em `hud/Provas.tsx`: `Documento` (a "prova": folha de lei/súmula em `tipo="moldura" | "celular" | "tv"`, trecho grifado em amarelo linha a linha de `grifoA` a `grifoB`, carimbo opcional), `LinhaTempo` (marcos + faixa verde "protegida", marco riscado), `TesteGravidez`, `SeloLaquila` (monograma sem foto). Johann pediu: **sempre que a fala citar artigo, súmula ou "prova", mostrar a folha numa moldura, celular ou TV**, com o texto literal do dispositivo.
- **`wordT` pega a palavra dentro de outra frase**: `w('Olha')` achou o "olha" de "não olha" (mesma palavra, sem diferença de maiúscula) e a cena entrou 1,6 s antes. Para palavra que abre frase, passe `depoisDe` com a última palavra da frase anterior.
