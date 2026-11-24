# Manual do estilo Maquete

> Para a IA que vai editar (Claude, ChatGPT/Codex). Este manual ensina a **chegar neste nível em qualquer assunto**. A assinatura do estilo (maquete de mesa em papel com peões de madeira e um documento que se preenche) é **um exemplo** da lógica; o exemplo em `exemplo/` é referência de **nível**, não um molde para copiar.

**Índice:** (a) a lógica: da fala às cenas 3D · (b) o estilo da animação · (c) as ferramentas · (d) a moldura · (e) a legenda · (f) os efeitos sonoros · (g) a virada de figurino.

---

## (a) A lógica: transformar uma explicação falada em cenas 3D animadas

### 1. O mapa da fala
Divida a transcrição em **batidas: uma frase por batida** (frase longa = 2). Marque o **papel**: *gancho, problema, atenção ("Espera."), partes (os itens do documento), cada item, risco, o jeito certo, conclusão*. O exemplo (advogado, doação da casa ao filho) e a mesma estrutura em dois assuntos diferentes:

| Papel | Exemplo: 3 cláusulas da doação | Cripto: 3 critérios antes de comprar | Relacionamento: 3 combinados para morar junto |
|---|---|---|---|
| Gancho | "Vai doar sua casa pro seu filho?" → a casinha de papel desliza de um peão grande para um menor, com a chave dourada | "Vai comprar essa moeda?" → a carteira de papel passa do peão investidor para a moeda (disco de latão liso) | "Vai morar junto?" → a casinha passa para o par de peões, com a chave |
| Atenção | "Espera." → tudo congela no ar, traço ‖ | "Espera." idem | "Espera." idem |
| Partes | documento "ESCRITURA" com 3 linhas vazias destacadas ("sem essas três cláusulas") | documento "CRITÉRIOS" com 3 linhas vazias | documento "COMBINADOS" com 3 linhas vazias |
| Item 1 | "Reversão": a casa vai ao filho e uma seta de tinta a traz de volta | "Objetivo": o peão aponta a meta; linha 1 ganha ✓ | "Contas": duas carteirinhas de papel divididas ao meio |
| Item 2 | "Incomunicabilidade": alianças se separam, linha tracejada contorna a casa | "Limite": uma pilha de moedas de papel dentro de um círculo tracejado | "Espaço": a casinha ganha um quarto à parte, com porta |
| Item 3 | "Usufruto": moldura de latão (a mais importante); a janela acende com o peão dentro | "Saída": a porta da maquete abre, o peão sai com a carteira | "Combinar de novo": dois peões viram um para o outro; luz quente na janela |
| Risco | rachaduras finas, a casa balança em "sair perdendo" | rachadura na pilha na "compra por impulso" | rachadura na parede no "sem combinar" |
| Conclusão | "Doar é amor. / Cláusula é proteção." sobre a casa com anel de latão e o documento selado | "Compra é decisão. / Critério é proteção." + carteira com anel | "Casa é afeto. / Combinado é proteção." |

### 2. Um objeto concreto por ideia
O que **pode ser fotografado** vira a **própria maquete de papel** (casa, carro, loja, pilha de moedas). O que é **abstrato** vira uma **metáfora física da mesa**. Dicionário (invente suas linhas na mesma lógica):

| Ideia | Objeto na mesa |
|---|---|
| lista de condições, cláusulas, critérios, passos | **linhas numeradas do documento**: vazias, ganham o nome (a caneta) e o ✓ marinho na palavra |
| pessoa | **peão de madeira torneada** (sem rosto): pai/mãe maior, filho menor, outro tom (bordo) para o cônjuge |
| bem, patrimônio, produto | **maquete de papel**: casinha, carro, loja, pilha de moedas, carteira |
| transferência, entrega | o objeto **desliza** de um peão ao outro com uma **chave dourada** indo junto |
| risco, ameaça | **rachaduras finas** na parede e a peça que **inclina** e balança 2–3° |
| proteção, garantia | **anel de latão** em volta da peça, ou um **escudinho** de latão sobre ela |
| divisão, partilha, limite | **linha tracejada** que cruza a mesa **e contorna** o objeto protegido, que fica inteiro de um lado |
| vínculo, acordo entre duas partes | **duas alianças** douradas; separar = rompimento; junto = vínculo |
| retorno, reversão, volta | **seta curva de tinta** que traz a peça de volta ao dono |
| permanência, "continua morando" | a **janela acende** (luz quente `#FFD48A`) com o peão **dentro** |
| formalização, validade | **selo** de latão no documento; selo de cera marinho na conclusão |
| pausa, atenção, "espera" | **tudo congela no ar**, cores caem 50% e um **‖** de caneta aparece |
| tempo | a luz da mesa percorre o dia (o sol cruza, as sombras giram) |

### 3. Um mundo só por vídeo
**Uma mesa de papel**: o documento fica na origem e o **diorama** (peões, casinha) à direita (`X0 = 100`). A câmera **passeia pela mesa**: cada frase é um enquadramento novo, ligado ao anterior por **movimento contínuo**. A ideia nova é uma peça que entra, ou a câmera indo ao outro lado da mesa. Nunca um slide novo, nunca um corte. Para falar de um item, a câmera faz um **close na linha** do documento; para encenar, volta ao diorama.

### 4. Câmera, materiais, luz
- **Câmera sempre viva**: um enquadramento parado ainda **respira** (empurra 4% e gira 1,4° em 7 s); os movimentos entre enquadramentos duram **0,5–0,7 s** com ease-in-out.
- **Um movimento maior no "uau"** (2–2,5 s): na tela cheia, a câmera **desce da vista de cima para o frontal** (pitch 16° → 30°), a folha dobra e ganha o selo.
- **Materiais foscos e táteis**: papel (rugosidade 0,86, fibras), madeira torneada com verniz leve, latão metálico com reflexo de estúdio. **Luz de estúdio suave com sombra de contato.**
- **Nada de neon, partículas, grades genéricas ou brilho atrás da pessoa.**

### 5. Na palavra exata
Cada peça entra **na palavra que a nomeia (±0,15 s)**; o `em` vem de `palavras.json`, **em ordem de fala**, encadeado. O nome na linha do documento começa a ser escrito na palavra do item; o ✓ aparece **0,12 s depois** (depois do nome inteiro). **Nunca segundos fixos.**
```ts
// src/palavras.ts
import palavras from '../public/palavras.json';           // [{w, s, e}]
const norm = (w: string) => w.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]/g, '');
export const wordT = (txt: string, nth = 1, depoisDe = -1) => {      // n-ésima ocorrência que começa DEPOIS de `depoisDe`; falha alto
  let n = 0;
  for (const p of palavras) if (p.s > depoisDe + 1e-6 && norm(p.w) === norm(txt) && ++n === nth) return p;
  throw new Error(`palavra não achada: "${txt}" (ocorrência ${nth}) depois de ${depoisDe}s`);
};
const espera = wordT('Espera', 1, 0), primeiro = wordT('Primeiro', 1, espera.s), reversao = wordT('reversão', 1, primeiro.s);
export const T = {espera: espera.s, item1: reversao.s /* ... */};
```

### 6. Texto mínimo
O texto vive **no documento** (título em versal espaçada, 1 a 3 palavras por linha, Sora 700) e na **frase-lição final**. **Número só se for falado**; sem dado, **modo ilustrativo** (documento "critérios", peão investidor, carteira de papel, etiqueta "ilustrativo").

### 7. Progressão
**Apresenta** (o par de peões e o bem) → **atenção** ("Espera.": congela) → **desmonta em partes** (o documento com as linhas vazias) → **item por item** (close na linha → nome + ✓ → cena na mesa) → **mostra o risco** (rachadura, inclina) e **o certo** (anel, escudo, janela acesa) → **fecha numa imagem-resumo** que dá para tirar print (a frase-lição + o documento selado). Comparações e antes/depois entram **PRONTAS** (≤ 0,3 s).

### 8. Onde a pessoa fica
1. **Gancho** em tela cheia (rosto no eixo) com a tarja. 2. **Virada** pela linha de luz. 3. **Explicação**: mesa em cima, pessoa na moldura embaixo. 4. **Conclusão em tela cheia, sem ela** (últimos 4–9 s): o palco cresce sobre a moldura em 0,6 s; a folha continua **por baixo da moldura** nos closes finais (o 3D aparece nas margens, nunca sobre a moldura). 5. **Volta/fechamento** pela mesma linha de luz. **Nunca troque o layout no meio de uma frase.**

---

## (b) O estilo da animação

**Easing e tempos:** entradas com **ease-out forte** `cubic-bezier(0.16, 1, 0.3, 1)` em 0,3–0,6 s; câmera em ease-in-out; peças físicas **assentam** com um pequeno achatamento; texto da conclusão entra **subindo por máscara** (0,36 s); o ✓ se desenha com traço (0,24 s); nada linear duro, nada que mude num quadro só (pulsos ≥ 4–6 quadros). **Ritmo:** algo muda a cada ~1,5–2,5 s; nada parado > 2,5 s sem movimento interno (a "respiração" da câmera conta); a câmera nunca para de vez.

**Paleta (hex):** papel `#F7F2E7` (sombra `#E9E1D1`) · mesa `#EFE8DC` · fundo do palco `#F4EFE6`→`#E7DFD0` · **tinta marinho** `#1F2F4A` (suave `#4A5A74`) · telhado `#2A3A55` · parede `#F8F4EB` · nogueira `#6E4A30` (escura `#4A3020`) · bordo `#C29A6C` · **latão (o único acento)** `#B88E4E` / `#C9A05A` / claro `#E3C489` · luz quente da janela `#FFD48A` · borda da moldura `#24344F` · linha de luz `#E9D3A6`.

**Tipografia:** Sora 800 nos títulos e na frase-lição (112 px e 88 px, tracking −0,025em, entrelinha 1,06); Sora 700 nos rótulos do documento; título do documento em **versal espaçada** (`letter-spacing` 14 px); Manrope 600 em notas. Nada condensado, nada abaixo de 28 px na tela.

**Materiais**
- papel: `MeshStandardMaterial` `roughness 0.86` + textura de canvas com **fibras** (≈ 2600 riscos de 4–20 px, alfa 0,05–0,12) e grão;
- madeira dos peões: `MeshPhysicalMaterial` com textura de veios (nogueira/bordo), `roughness 0.5`, `clearcoat 0.35`, `clearcoatRoughness 0.4`;
- latão: `metalness 1`, `roughness 0.3`, `envMapIntensity 1.15`;
- vidro da janela: `#2C3445`, `roughness 0.18`; quando acende, emissivo `#FFD48A`;
- selo de latão (folha serrilhada em relevo) e selo de cera marinho (borda irregular, `bevelThickness 0.55`).

**Luz:** chave `DirectionalLight #FFF3E2` intensidade 2,6 (sombra 4096, `radius 9`, `blurSamples 20`), hemisfério `#FFFFFF/#D8CBB4` 1,05, preenchimento frio `#E6EDF5` 0,42, `RoomEnvironment` 0,55; sombra de contato só num plano `ShadowMaterial #4A3725` opacidade 0,3.

### Trechos de código

**1. Peão de madeira torneada (sem rosto) e a casinha de papel** (`src/mundo/geo.ts`)
```ts
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
// unidades ≈ "cm de maquete": peão 30 de altura, casinha 22 x 18 x 23,5
export const pegBody = () => {                                         // perfil torneado (x = raio, y = altura)
  const perfil = [[0, 0], [5.4, 0], [5.9, 0.35], [6.05, 1.1], [5.95, 2.4], [5.5, 5], [5, 9], [4.6, 13], [4.3, 16.2], [3.9, 18.2], [3, 19.6], [2.3, 20.4], [2.15, 21.2], [0, 21.4]];
  const g = new THREE.LatheGeometry(perfil.map(([x, y]) => new THREE.Vector2(x, y)), 64); g.computeVertexNormals(); return g;
};
export const pegHead = () => new THREE.SphereGeometry(4.55, 48, 32).translate(0, 25.3, 0);   // filho = o mesmo peão em escala 0,6
export const HOUSE = {w: 22, d: 18, wallH: 14, apex: 23.5, over: 1.6, roofT: 0.9};
export const paredes = () => {                                          // empena (pentágono) extrudada
  const {w, d, wallH, apex} = HOUSE, s = new THREE.Shape();
  s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, wallH); s.lineTo(0, apex); s.lineTo(-w / 2, wallH); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, {depth: d, bevelEnabled: true, bevelThickness: 0.18, bevelSize: 0.18, bevelSegments: 2, curveSegments: 1});
  g.translate(0, 0, -d / 2); g.computeVertexNormals(); return g;
};
export const aguaTelhado = () => {                                      // 2 painéis inclinados em ±atan2(apex-wallH, w/2)
  const {w, d, wallH, apex, over, roofT} = HOUSE;
  return new RoundedBoxGeometry(Math.hypot(w / 2, apex - wallH) + over, roofT, d + over * 2, 2, 0.25);
};
// materiais: parede '#F8F4EB' rough .86; telhado '#2A3A55' rough .72; porta nogueira; janela vidro '#2C3445' rough .18.
```

**2. O documento: textura de canvas que se preenche** (nome a caneta + check desenhado), redesenhada a cada quadro (`src/mundo/deed.ts`)
```ts
export const DEED = {w: 64, h: 50, texW: 2048, texH: 1600};             // folha em unidades de maquete; textura 2048 x 1600
export const ROWS_Y = [610, 935, 1260];                                  // y de cada linha na textura
export const rowZ = (i: number) => -((DEED.texH / 2 - ROWS_Y[i]) / DEED.texH) * DEED.h;   // z da linha i com a folha deitada na origem (para a câmera do close)
export type DeedSt = {lab: number[]; chk: number[]; brass: number};      // 0..1 por linha (nome escrito, check desenhado); moldura de latão na linha mais importante
export function drawDeed(g: CanvasRenderingContext2D, titulo: string, rotulos: string[], st: DeedSt) {
  const W = DEED.texW, H = DEED.texH;
  g.fillStyle = '#F7F2E7'; g.fillRect(0, 0, W, H);                       // papel (as fibras vêm por cima, de uma textura pré-gerada)
  g.strokeStyle = '#24344F'; g.lineWidth = 3; g.strokeRect(70, 70, W - 140, H - 140);
  g.fillStyle = '#1F2F4A'; g.textAlign = 'center'; g.font = '800 92px Sora'; (g as any).letterSpacing = '14px';
  g.fillText(titulo.toUpperCase(), W / 2, 330);                          // título em versal espaçada
  (g as any).letterSpacing = '0px';
  rotulos.forEach((rot, i) => {
    const y = ROWS_Y[i];
    g.strokeStyle = 'rgba(31,47,74,0.35)'; g.lineWidth = 4; g.beginPath(); g.moveTo(380, y + 36); g.lineTo(1800, y + 36); g.stroke();   // linha de base
    g.strokeStyle = '#1F2F4A'; g.lineWidth = 6; g.strokeRect(236, y - 62, 76, 76);                                                       // caixa do check
    g.font = '700 40px Sora'; g.textAlign = 'right'; g.fillStyle = '#4A5A74'; g.fillText(String(i + 1), 200, y);                          // nº da linha (só se foi falado)
    g.save(); g.beginPath(); g.rect(380, y - 110, 1500 * st.lab[i], 160); g.clip();                                                        // nome revelado da esquerda p/ direita, "a caneta"
    g.textAlign = 'left'; g.fillStyle = '#1F2F4A'; g.font = '700 84px Sora'; g.fillText(rot, 380, y); g.restore();
    const L = 160; g.setLineDash([L, L]); g.lineDashOffset = L * (1 - st.chk[i]);                                                          // check desenhado com traço
    g.strokeStyle = '#1F2F4A'; g.lineWidth = 10; g.lineCap = 'round'; g.beginPath(); g.moveTo(250, y - 20); g.lineTo(276, y + 2); g.lineTo(326, y - 54); g.stroke(); g.setLineDash([]);
  });
}
// a cada quadro: drawDeed(ctx, titulo, rotulos, estado(t)); texture.needsUpdate = true;
// estado: lab[i] = prog(t, em, em + 0.5); chk[i] = prog(t, em + 0.12, em + 0.36)   (o check depois do nome inteiro)
```

**3. "Espera." — congelar tudo** (o tempo dos objetos segura; a câmera e a legenda seguem)
```ts
export const congelado = (t: number) => t >= T.espera && t < T.sem;     // T.sem = a palavra que retoma ("Sem essas três cláusulas...")
export const tObj = (t: number) => (congelado(t) ? T.espera : t);        // objetos em movimento leem tObj(t): param no ar
// ao soltar, eles assentam/saem em 0,3 s (prog(t, T.sem, T.sem + 0.3)), nunca com um salto
export const freezeFilter = (t: number) => {                              // as cores caem 50%
  const f = congelado(t) ? prog(t, T.espera, T.espera + 0.12) : 0;
  return f > 0.001 ? `saturate(${1 - 0.5 * f}) brightness(${1 + 0.02 * f})` : undefined;   // style={{filter}} no palco 3D
};
// o traço de pausa (‖): dois traços de caneta (SVG path, strokeDasharray 1 com pathLength 1) ao lado da peça parada: 13 px, linecap round, #1F2F4A; o 2º traço 0,1 s depois
```

**4. Câmera única da mesa: enquadramentos ligados por movimento contínuo** (`src/mundo/cam.ts`)
```ts
export type Shot = {x: number; y: number; z: number; dist: number; yaw: number; pitch: number; cy: number; f: number};
const S = (x: number, y: number, z: number, dist: number, yaw: number, pitch: number, cy = 500, f = 2400): Shot => ({x, y, z, dist, yaw, pitch, cy, f});
export const X0 = 100;                                                   // o diorama fica em x = X0; o documento na origem
export const DOC_A = S(0, 0, 0.8, 198, 0, 58, 488);                      // documento inteiro visto de cima (58°)
export const DIO_A = S(X0, 17.5, -3, 222, -9, 17);                       // diorama de frente, câmera baixa
export const LINHA = (i: number) => S(2.5, 0, rowZ(i) + 1.2, 150 + 8 * i, i % 2 ? 3 : -3, 62, 512 + 70 * i);   // close de cada linha
export const FINAL = S(X0, 6, 13, 150, 0, 30, 1000);                      // tela cheia: frontal, cy desce
const MOVES = [{a: T.vai - 0.1, b: T.vai + 0.5, to: DIO_A}, {a: T.sem + 0.06, b: T.tres + 0.04, to: DOC_A}, {a: T.item1 - 0.12, b: T.item1 + 0.42, to: LINHA(0)} /* ... */];
const mix = (a: Shot, b: Shot, k: number) => Object.fromEntries(Object.keys(a).map((n) => [n, (a as any)[n] + ((b as any)[n] - (a as any)[n]) * k])) as Shot;
const respira = (s: Shot, desde: number, t: number): Shot => { const h = 1 - (1 - clamp01((t - desde) / 7)) ** 2; return {...s, dist: s.dist * (1 - 0.04 * h), yaw: s.yaw + 1.4 * h}; };
export const shotAt = (t: number): Shot => {
  let cur = DOC_A, fim = 0;
  for (const m of MOVES) {
    if (t >= m.b) { cur = m.to; fim = m.b; continue; }
    if (t > m.a) return mix(respira(cur, fim, m.a), m.to, EASE_INOUT(clamp01((t - m.a) / (m.b - m.a))));
    break;
  }
  return respira(cur, fim, t);
};
const D2R = Math.PI / 180;
export const applyShot = (cam: THREE.PerspectiveCamera, s: Shot) => {
  const yaw = s.yaw * D2R, pitch = s.pitch * D2R, alvo = new THREE.Vector3(s.x, s.y, s.z);
  const dir = new THREE.Vector3(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
  cam.position.copy(alvo).addScaledVector(dir, s.dist); cam.up.set(0, 1, 0); cam.lookAt(alvo);
  const Hf = 2 * Math.max(s.cy, 1920 - s.cy), y0 = Hf / 2 - s.cy;           // janela virtual maior: o eixo óptico cai em y = cy
  cam.fov = (2 * Math.atan(Hf / 2 / s.f)) / D2R; cam.aspect = 1080 / Hf; cam.near = 4; cam.far = 4000;
  cam.setViewOffset(1080, Hf, 0, y0, 1080, 1920); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
};
```
`cy` (≈ 470–660 no palco; ~1000 na tela cheia) decide **onde** na tela de 1080×1920 o objeto fica: o palco é só `y 0–760`. O topo da folha fica abaixo do selo do topo (y ≥ ~190) e a linha de baixo aparece inteira ou some **inteira** atrás da moldura (nada cortado na borda).

**5. Risco, proteção e divisão**
```ts
// RISCO: decal de rachaduras finas (textura transparente, linhas #1F2F4A a 35%) sobre a parede + a casa balança e inclina
const k = prog(t, T.risco, T.risco + 0.4), balanco = Math.sin((t - T.risco) * 9) * Math.exp(-(t - T.risco) * 2.5);
casa.rotation.z = 0.05 * k + 0.025 * balanco;                       // ~2–3°, amortecido
// PROTEÇÃO: anel de latão (TorusGeometry) que "pousa" em volta (escala 1,3 → 1 em 0,3 s, ease-out) ou escudinho de latão sobre a peça
// DIVISÃO: linha tracejada que atravessa a mesa e CONTORNA o objeto protegido (semicírculo de raio r em volta dele)
export const divisao = (cx: number, r: number, z0 = -60, z1 = 60, n = 160) => Array.from({length: n + 1}, (_, i) => {
  const z = z0 + ((z1 - z0) * i) / n, desvio = Math.abs(z) < r ? Math.sqrt(r * r - z * z) : 0;      // objeto em z = 0
  return new THREE.Vector3(cx + desvio, 0.05, z);                                                    // desenhe com Line2 + LineMaterial({linewidth: 0.6, dashed: true}) crescendo na palavra
});
```

**6. A frase-lição da tela cheia: tipografia editorial que sobe por máscara, na fala**
```tsx
const Palavra: React.FC<{w: string; em: number; cor?: string}> = ({w, em, cor = '#1F2F4A'}) => {
  const t = useCurrentFrame() / FPS, p = prog(t, em - 0.06, em + 0.3, EASE_OUT);
  return (
    <span style={{display: 'inline-block', clipPath: 'inset(-0.2em -0.1em -0.25em -0.1em)', marginRight: '0.24em'}}>
      <span style={{display: 'inline-block', transform: `translateY(${(1 - p) * 125}%)`, opacity: p, color: cor}}>{w}</span>
    </span>
  );
};
export const FraseLicao: React.FC = () => (
  <div style={{position: 'absolute', left: 0, width: 1080, top: 232, textAlign: 'center', fontFamily: 'Sora', fontWeight: 800, letterSpacing: '-0.025em', lineHeight: 1.06, color: '#1F2F4A', whiteSpace: 'nowrap'}}>
    <div style={{fontSize: 112}}>{/* "Doar" "é" "amor." */}</div>
    <div style={{fontSize: 88, marginTop: 14}}>{/* "Cláusula" "é" "proteção." + sublinhado de latão (SVG path, strokeDashoffset) */}</div>
    <div style={{fontSize: 54, fontWeight: 700, letterSpacing: '-0.01em', color: '#4A5A74', marginTop: 30}}>{/* fecho pequeno: "de ambos." */}</div>
  </div>
);
// a legenda fica ESCONDIDA durante a frase-lição (o texto grande já é a legenda) e volta no fechamento
```

**7. A cena 3D e a luz**
```tsx
<ThreeCanvas width={1080} height={1920} dpr={1} shadows="variance" gl={{alpha: true, antialias: true}} style={{position: 'absolute', left: 0, top: 0}}
  onCreated={({gl, scene}) => { gl.setClearColor(0x000000, 0);
    const pm = new THREE.PMREMGenerator(gl); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55; pm.dispose(); }}>
  <Rig />                                                                {/* applyShot(camera, shotAt(t)) a cada quadro */}
  <hemisphereLight args={['#FFFFFF', '#D8CBB4', 1.05]} />
  <directionalLight color="#FFF3E2" intensity={2.6} position={[-95 + 50, 90, 120]} castShadow shadow-mapSize={[4096, 4096]} shadow-radius={9} shadow-blurSamples={20} shadow-bias={-0.0004}
    shadow-camera-left={-260} shadow-camera-right={260} shadow-camera-top={230} shadow-camera-bottom={-230} shadow-camera-near={10} shadow-camera-far={900} />
  <directionalLight color="#E6EDF5" intensity={0.42} position={[210, 70, 160]} />
  <mesh rotation-x={-Math.PI / 2} position={[50, 0, 0]} receiveShadow><planeGeometry args={[900, 700]} /><shadowMaterial color="#4A3725" opacity={0.3} transparent /></mesh>
  {/* mesa como OCLUSOR invisível (colorWrite=false, depthWrite=true) um pouco abaixo: o que afunda "entra" de verdade na casa por trás */}
</ThreeCanvas>
```
O fundo de papel (gradiente `#F1EBE1 → #E8E0D2 → #E2D9C9` com uma "poça" de luz `radial-gradient` atrás do objeto) é **HTML por baixo** do canvas transparente; a mesma poça desce com a câmera na tela cheia, para não haver salto.

### Armadilhas que já custaram caro
- **Materiais compartilhados com opacidade**: dois peões com o mesmo material fazem o último a renderizar decidir a opacidade de todos. Um material por peça quando há fade.
- **Texto em canvas antes da fonte carregar**: segure o render (`delayRender`) até `document.fonts.load('800 120px Sora')`; redesenhe a textura do documento a cada quadro.
- **Folha cortada pela moldura**: nos closes das linhas, o topo da folha fica abaixo do selo e a última linha aparece inteira (ou some inteira) acima da moldura.
- **Casinha "deitada"**: numa vista de cima de 48° ela parece deitada; 40° mantém a casa em pé.
- **Rachadura que se come a legenda**: a legenda mora em y ~1490, o palco acaba em 760; nada do 3D desce até lá, exceto na tela cheia.
- **Peso**: sombra 4096 + VSM pesa; meça um still antes de renderizar tudo.

---

## (c) As ferramentas: o que instalar e como conferir

Execute na ordem e confira cada passo antes de seguir. Nada aqui exige conta paga.

**1. Node 18 ou mais novo.**
```bash
node -v        # v18+ (ideal v20 ou v22). Se faltar ou for velho: baixe o LTS em nodejs.org
```

**2. Compilador (a transcrição compila o whisper.cpp na primeira vez).**
```bash
xcode-select --install                 # Mac
sudo apt install build-essential cmake # Linux
# Windows: Visual Studio Build Tools + cmake (ou use o WSL)
```

**3. Pasta do projeto FORA de pasta sincronizada com a nuvem** (iCloud em Documentos/Mesa, OneDrive, Dropbox, Google Drive: eles esvaziam arquivos locais e o Node trava lendo `node_modules`). Use `~/Movies` no Mac ou `C:\Videos` no Windows. Deixe **~3,5 GB livres**.
```bash
mkdir ~/Movies/edicao-meu-video && cd ~/Movies/edicao-meu-video
npm init -y
```

**4. Remotion + 3D.** Todos os pacotes `@remotion/*` na MESMA versão, sem `^`.
```bash
npm i remotion@4.0.527 @remotion/cli@4.0.527 @remotion/three@4.0.527 @remotion/fonts@4.0.527 \
  @remotion/google-fonts@4.0.527 @remotion/layout-utils@4.0.527 @remotion/install-whisper-cpp@4.0.527 \
  react@19 react-dom@19 three@0.186.1 @react-three/fiber@9.8.1 simplex-noise
npm i -D typescript @types/react @types/node @types/three
```
`three@0.186.1` + `@react-three/fiber@9.8.1` + `@remotion/three` são o trio do 3D. `@remotion/layout-utils` mede a largura do texto da legenda. `simplex-noise` serve para as deformações "feitas à mão".

**5. A skill oficial do Remotion.**
```bash
npx skills add remotion-dev/skills
```
Depois **carregue a skill `remotion-best-practices`** antes de escrever qualquer código de composição.

**6. ffmpeg: use o do próprio Remotion** (não precisa de Homebrew).
```bash
npx remotion ffmpeg -version
npx remotion ffprobe -version
```
Se `npx remotion ffmpeg -filters` não listar `loudnorm`, use um ffmpeg completo (`brew install ffmpeg`, winget ou apt) só na etapa de masterização.

**7. Transcrição com tempo por palavra** (a base de tudo: cada peça entra na palavra que a nomeia). Na primeira vez baixa o whisper.cpp 1.7.2 e o modelo `large-v3-turbo` (~1,6 GB), mais o navegador de render do Remotion (~100 MB). Salve como `ferramentas/transcrever.mjs`:
```js
import path from 'node:path';
import fs from 'node:fs';
import {installWhisperCpp, downloadWhisperModel, transcribe} from '@remotion/install-whisper-cpp';
const [, , wav, saida = 'public/palavras.json', idioma = 'pt'] = process.argv;
const to = path.join(process.cwd(), 'whisper.cpp');
await installWhisperCpp({to, version: '1.7.2'});
await downloadWhisperModel({model: 'large-v3-turbo', folder: to});
const r = await transcribe({inputPath: wav, whisperPath: to, whisperCppVersion: '1.7.2', model: 'large-v3-turbo', language: idioma, tokenLevelTimestamps: true});
const palavras = [];
for (const t of r.transcription) {
  const txt = t.text;
  if (!txt.trim() || /^\[_.*_\]$/.test(txt.trim())) continue;       // marcas internas do whisper
  const s = t.offsets.from / 1000, e = t.offsets.to / 1000;
  if (txt.startsWith(' ') || !palavras.length) palavras.push({w: txt.trim(), s, e});   // token com espaço = palavra nova
  else { palavras.at(-1).w += txt.trim(); palavras.at(-1).e = e; }                    // pontuação/sufixo cola na anterior
}
fs.writeFileSync(saida, JSON.stringify(palavras, null, 1));
console.log(palavras.length, 'palavras');
```
O áudio entra em WAV 16 kHz mono: `npx remotion ffmpeg -y -i public/cut.mp4 -ar 16000 -ac 1 work/audio.wav`. Sem Remotion/whisper.cpp, serve também `openai-whisper` (`pip install openai-whisper`, `--word_timestamps True`), desde que a saída vire o mesmo `[{w, s, e}]`.

**8. Rastreio do rosto** (a moldura segue o rosto quando a pessoa se mexe). Qualquer detector serve; este usa OpenCV e amostra 6 vezes por segundo (`pip install opencv-python`). Salve como `ferramentas/rosto.py`:
```python
import cv2, json, sys
cap = cv2.VideoCapture(sys.argv[1]); fps = cap.get(cv2.CAP_PROP_FPS); passo = max(1, int(fps / 6))
det = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
saida, i = [], 0
while True:
    ok, f = cap.read()
    if not ok: break
    if i % passo == 0:
        r = det.detectMultiScale(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), 1.1, 6, minSize=(150, 150))
        if len(r):
            x, y, w, h = max(r, key=lambda b: b[2] * b[3])
            saida.append({"t": round(i / fps, 3), "x": int(x + w / 2), "y": int(y + h / 2), "w": int(w), "h": int(h)})
    i += 1
json.dump(saida, open(sys.argv[2], 'w'))
```
No Mac, o Vision do sistema (`VNDetectFaceRectanglesRequest`, via Swift) e o MediaPipe são mais firmes que o Haar; qualquer um que gere o mesmo `[{t, x, y, w, h}]` (em pixels do vídeo 1080×1920) serve. Olhe 3 quadros de verdade para confirmar que a caixa está no rosto.

**9. Placa de vídeo / WebGL.** O 3D é WebGL. Renderize sempre com `--gl=angle`. Qualquer Mac Apple Silicon ou PC com GPU serve; sem GPU o render fica lento demais.

**10. Opcional: IA de vídeo para a troca de roupa** (veja a parte g). Não é necessária para o estilo funcionar.

**11. Onde NÃO roda:** num chat sem terminal (ChatGPT ou Claude no navegador). Nesse caso pare e explique ao usuário; não entregue uma versão simplificada.

**Esqueleto mínimo do projeto** (`src/index.ts`, `src/Root.tsx`), para a IA não perder tempo:
```tsx
// src/index.ts
import {registerRoot} from 'remotion';
import {Root} from './Root';
registerRoot(Root);

// src/Root.tsx
import {Composition} from 'remotion';
import {Edicao} from './Edicao';
export const FPS = 30;
export const Root = () => (
  <Composition id="Edicao" component={Edicao} width={1080} height={1920} fps={FPS} durationInFrames={DURACAO_EM_QUADROS} />
);
// DURACAO_EM_QUADROS = round(duração do public/cut.mp4 em segundos * 30) (confira com `npx remotion ffprobe`)
```
`tsconfig.json`: `{"compilerOptions":{"target":"ES2022","module":"ESNext","moduleResolution":"bundler","jsx":"react-jsx","strict":true,"skipLibCheck":true,"resolveJsonModule":true}}`.

**Fontes.** Sora 700/800 e Manrope 600 (ou os `.ttf` locais com `loadFont` do `@remotion/fonts`). Segure o render até as fontes carregarem (`delayRender`/`continueRender`), inclusive para o 3D: as texturas de canvas com texto só ficam certas depois disso.

**Render** (sempre com `--gl=angle`):
```bash
npx remotion render src/index.ts Edicao out/bruto.mp4 --gl=angle --codec=h264 --crf=16 \
  --color-space=bt709 --pixel-format=yuv420p --concurrency=4
# prévia barata de um quadro (use no lugar de renderizar tudo):
npx remotion still src/index.ts Edicao out/q.png --frame=300 --gl=angle
```
**Masterização do áudio: −14 LUFS, pico real ≤ −1,5 dBTP** (duas passadas):
```bash
npx remotion ffmpeg -i out/bruto.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -
npx remotion ffmpeg -y -i out/bruto.mp4 -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=<I>:measured_TP=<TP>:measured_LRA=<LRA>:measured_thresh=<thresh>:offset=<offset>:linear=true" \
  -c:v copy -c:a aac -b:a 256k -ar 48000 out/final.mp4
npx remotion ffprobe -show_streams out/final.mp4 | grep -E "color_space|color_primaries|color_transfer"   # bt709
```


---

## (d) A moldura: a pessoa dentro do cartão, sempre centralizada

**Forma (valores aprovados):**
- cartão de **cantos arredondados, raio 46 px**;
- **borda fina de 2,5 px** na cor `#24344F` (o marinho da tinta; a borda sempre usa uma cor do próprio mundo do modelo);
- **sombra suave**: `0 30px 70px rgba(31,47,74, 0.22), 0 6px 18px rgba(31,47,74, 0.12)`;
- **fundo natural** da gravação: nada de recorte da pessoa, nada de brilho atrás dela, nada de mudar a cor do vídeo (nem "clarear" gravação de celular).

**Posição.** O palco 3D fica em cima (`y 0–760`) e a moldura **larga**, embaixo (`x 40–1040`, `y 780–1856`). **Nunca** uma coluna lateral estreita: a pessoa não vira um "selinho".

**A pessoa dentro da moldura:**
- **centralizada: rosto no eixo vertical x = 540**, com o rosto em torno de **y 1230**;
- **cabeça inteira**: pelo menos **26 px** entre o topo do cabelo e a borda de cima da moldura;
- **escala fixa ≈ 0,94**, sem zoom no rosto e sem "punch" alternado entre trechos.

**Acompanhar o rosto.** O rastreio (parte c, passo 8) guarda onde o rosto está a cada ~0,17 s. A moldura move o vídeo para manter o rosto no alvo. Quando a pessoa se inclina para a câmera (o rosto cresce e sobe), a moldura **desce um pouco o vídeo** para a cabeça continuar inteira.
```tsx
// src/layout.ts
export const STAGE = {x: 0, y: 0, w: 1080, h: 760};
export const CARD = {x: 40, y: 780, w: 1000, h: 1076, r: 46};
export const FACE_TARGET = {x: 540, y: 1230};
// faceAt(t): {x, y, w, h} em px do vídeo 1080x1920, interpolado entre as amostras de rosto.json e SUAVIZADO
// (média móvel de ~0,5 s nos dois sentidos: o rosto nunca "treme" e a moldura nunca atrasa).
export const cardCam = (t: number) => {
  const f = faceAt(t);
  const s = 0.94;                                   // escala fixa
  let tx = FACE_TARGET.x - f.x * s;
  let ty = FACE_TARGET.y - f.y * s;
  const topoCabelo = ty + (f.y - f.h * 0.85) * s;   // 0,85: caixa do detector + cabelo (ajuste olhando um still)
  if (topoCabelo < CARD.y + 26) ty += CARD.y + 26 - topoCabelo;   // se inclinou: desce o vídeo, cabeça inteira
  tx = Math.min(CARD.x, Math.max(CARD.x + CARD.w - 1080 * s, tx));   // o vídeo sempre cobre a moldura
  ty = Math.min(CARD.y, Math.max(CARD.y + CARD.h - 1920 * s, ty));
  return {s, tx, ty};
};
```
```tsx
// src/Moldura.tsx
export const Moldura: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  const c = cardCam(t);
  return (
    <div style={{position: 'absolute', left: CARD.x, top: CARD.y, width: CARD.w, height: CARD.h, borderRadius: CARD.r,
      boxShadow: '0 30px 70px rgba(31,47,74,0.22), 0 6px 18px rgba(31,47,74,0.12)'}}>
      <div style={{position: 'absolute', inset: 0, borderRadius: CARD.r, overflow: 'hidden', background: '#000'}}>
        <div style={{position: 'absolute', left: -CARD.x, top: -CARD.y, width: 1080, height: 1920}}>
          <OffthreadVideo muted src={staticFile('cut.mp4')}
            style={{width: 1080, height: 1920, transformOrigin: '0 0', transform: `translate(${c.tx}px, ${c.ty}px) scale(${c.s})`}} />
        </div>
      </div>
      <div style={{position: 'absolute', inset: 0, borderRadius: CARD.r, border: '2.5px solid #24344F', pointerEvents: 'none'}} />
    </div>
  );
};
```
**Regra do áudio:** a voz vem de **um único** `<Audio src={staticFile('cut.mp4')} />` montado o vídeo inteiro; todo `<OffthreadVideo>` do rosto é `muted`. Assim a voz continua quando a moldura some (tela cheia) e nunca dobra.

**Quando o layout muda (e nunca no meio de uma frase):**
1. **Gancho:** a pessoa em **tela cheia**, rosto no eixo central (se não estiver, recorte o vídeo na preparação com `crop` centrado no rosto, em vez de deslocar com bordas pretas). Por cima da cabeça, uma **tarja branca de cantos arredondados** (raio 40, sombra `0 10px 28px rgba(0,0,0,.35)`) com o texto do usuário: nome em Sora 800 74 px (#141414), conector em Sora 600 34 px (#6B6B6B) e **uma palavra grande** em Sora 800 88 px na cor de destaque `#B88E4E (latão)` (ex.: "Rafael Moura / explica / FINANCIAMENTO"). Nome ≥ 34 px, margem ≥ 64 px, nunca logo de marca.
2. **Virada:** uma **linha de luz** desce em 0,6 s (ease-in-out) no instante de uma palavra e revela o palco em cima e a moldura embaixo.
3. **Explicação:** palco em cima + moldura embaixo, uma batida por frase.
4. **Tela cheia (os últimos 4–9 s, ou o "uau"):** o palco **cresce de 760 px até a tela inteira em 0,6 s**, cobrindo a moldura, com a linha de luz na borda de baixo. A pessoa sai de quadro e a explicação continua com a voz. Mantenha a `<Audio>` montada.
5. **Volta/fechamento:** a mesma linha de luz ao contrário devolve a moldura (ou a tela cheia da pessoa).
```tsx
// linha de luz + progresso da virada
export const swapP = (t: number, at: number, dur = 0.6) => easeInOut(clamp01((t - at) / dur));   // easeInOut = Easing.bezier(0.65,0,0.35,1)
export const LightLine: React.FC<{y: number; cor: string}> = ({y, cor}) => (<>
  <div style={{position: 'absolute', left: 0, top: y - 150, width: 1080, height: 150, mixBlendMode: 'screen',
    background: `linear-gradient(180deg, ${cor}00 0%, ${cor}22 70%, ${cor}55 100%)`}} />
  <div style={{position: 'absolute', left: 0, top: y - 3, width: 1080, height: 6,
    background: `linear-gradient(90deg, ${cor}00, ${cor} 16%, #fff 50%, ${cor} 84%, ${cor}00)`,
    boxShadow: `0 0 22px 6px ${cor}AA, 0 0 70px 14px ${cor}55`}} />
</>);
// virada: acima da linha = palco + moldura (com a roupa trocada, se houver); abaixo = a pessoa em tela cheia
const pa = swapP(t, T_VIRADA) * 1920;
<div style={{position: 'absolute', inset: 0, clipPath: `inset(0 0 ${1920 - pa}px 0)`}}><Palco /><Moldura /></div>
<div style={{position: 'absolute', inset: 0, clipPath: `inset(${pa}px 0 0 0)`}}><PessoaTelaCheia /></div>
{pa > 0 && pa < 1920 && <LightLine y={pa} cor="#E9D3A6" />}
// tela cheia: o palco cresce por cima da moldura
const g = easeInOut(clamp01((t - T_TELA_CHEIA) / 0.6));
const base = 760 + (1920 - 760) * g;       // clipPath: inset(0 0 ${1920 - base}px 0) no palco; <LightLine y={base} /> enquanto 0 < g < 1
```
**Selo opcional** (texto livre, ex.: "conteúdo informativo"): uma pílula pequena no topo, `y ≈ 128`, Sora 700 ~26 px, sem competir com o palco.


---

## (e) A legenda dinâmica: a frase inteira de uma vez, em uma linha

**Regras fixas (aprovadas na série):**
- A **frase inteira de uma vez**: um bloco que entra com fade + subida de 10 px em 4–6 quadros (~0,14 s). **Nada de revelar palavra por palavra.**
- **Sempre UMA linha.** Frase longa vira blocos de uma linha em sequência; cada um aparece quando é dito e é trocado pelo seguinte.
- **Letra:** Sora 800, **~52 px**, branca, **contorno preto de 8 px** (`WebkitTextStroke: 8px #000` + `paintOrder: "stroke fill"`) + sombra leve. **Sem palavra colorida.**
- **Largura ≤ 800 px com o contorno** (≥ 140 px livres de cada lado) e até ~6 palavras por bloco. **O corpo nunca encolhe: o bloco divide.**
- **Nunca separe:** número falado em palavras ("três mil e trezentos", "nove em dez", "duas vezes e meia"); "um/uma" do que vem depois; um bloco de uma palavra solta (junte com o vizinho se couber); e termine o bloco antes de qualquer mudança de layout (virada, tela cheia).
- **Altura:** na linha do **peito**, dentro da moldura, **y ≈ 1470–1500** (nunca no rosto, nunca colada no queixo); na tela cheia **y ≈ 1480–1530**. **A base nunca abaixo de y 1540** (a interface do Reels cobre). Sobe se alguma caixa do palco ocupar essa faixa.
- Em vídeo de desafio/social (como estes Reels) legenda SIM; em vídeo longo de YouTube, não.

```ts
// src/legenda.ts  (blocos de uma linha a partir de palavras.json)
import {measureText} from '@remotion/layout-utils';
export type P = {w: string; s: number; e: number};
export type Bloco = {s: number; e: number; texto: string};
const FS = 52, MAXW = 790, MAXPAL = 6;                       // 790 + 8 px de contorno ≈ 800
const FRACA = new Set('a o as os um uma de da do das dos na no nas nos em e ou pro pra com que se sua seu por ao à mas sem'.split(' '));
const NUM = new Set('dois duas três quatro cinco seis sete oito nove dez onze doze vinte trinta quarenta cinquenta sessenta setenta oitenta noventa cem mil milhão milhões'.split(' '));
const nu = (w = '') => w.toLowerCase().replace(/[.,?!:;…"]+$/g, '');
const pont = (w: string) => /[.,?!:;…]$/.test(w);
const larg = (txt: string) => measureText({text: txt, fontFamily: 'Sora', fontWeight: '800', fontSize: FS, letterSpacing: '-0.01em'}).width;

// unidades que NÃO se partem: número falado ("três mil e trezentos", "nove em dez", "cem por cento") e "um/uma" + palavra
function unidades(ps: P[]): P[][] {
  const out: P[][] = []; let i = 0;
  while (i < ps.length) {
    let j = i;
    if (NUM.has(nu(ps[i].w)) || /^\d/.test(nu(ps[i].w))) {
      while (j + 1 < ps.length && !pont(ps[j].w)) {
        if (NUM.has(nu(ps[j + 1].w))) j += 1;
        else if (['e', 'em'].includes(nu(ps[j + 1].w)) && NUM.has(nu(ps[j + 2]?.w))) j += 2;
        else if (nu(ps[j + 1].w) === 'por' && nu(ps[j + 2]?.w) === 'cento') j += 2;
        else break;
      }
    } else if (['um', 'uma'].includes(nu(ps[i].w)) && i + 1 < ps.length) j = i + 1;
    out.push(ps.slice(i, j + 1)); i = j + 1;
  }
  return out;
}
export function blocos(ps: P[], quebras: number[] = []): Bloco[] {          // quebras = instantes de mudança de layout
  const un = unidades(ps), frases: P[][][] = []; let cur: P[][] = [];
  un.forEach((u, k) => {
    const ult = u.at(-1)!, prox = un[k + 1]?.[0], pausa = prox ? prox.s - ult.e : 99;
    cur.push(u);
    const fimFrase = /[.?!…]$/.test(ult.w) || pausa > 1.2 || (pausa > 0.35 && !FRACA.has(nu(ult.w)))
      || (prox && quebras.some((q) => ult.e <= q && prox.s >= q - 0.01));
    if (fimFrase) { frases.push(cur); cur = []; }
  });
  if (cur.length) frases.push(cur);
  const out: Bloco[] = [];
  for (const fr of frases) {
    let i = 0;
    while (i < fr.length) {
      let j = i;
      while (j + 1 < fr.length) {                                          // enche a linha
        const t = fr.slice(i, j + 2).flat();
        if (t.length > MAXPAL || larg(t.map((x) => x.w).join(' ')) > MAXW) break;
        j++;
      }
      while (j > i && j < fr.length - 1 && FRACA.has(nu(fr[j].at(-1)!.w))) j--;   // não termina em "de", "a", "na"...
      const ws = fr.slice(i, j + 1).flat();
      out.push({s: ws[0].s, e: ws.at(-1)!.e, texto: ws.map((x) => x.w).join(' ')});
      i = j + 1;
    }
  }
  return out;   // depois: bloco de 1 palavra curta (≤ 4 letras) ou < 0,45 s na tela → junte ao vizinho se couber em uma linha
}
```
```tsx
// src/Legenda.tsx
export const Legenda: React.FC<{blocos: Bloco[]; yAt: (t: number) => number}> = ({blocos, yAt}) => {
  const t = useCurrentFrame() / FPS;
  const i = blocos.findIndex((b, k) => t >= b.s - 0.05 && t < Math.min(b.e + 0.3, blocos[k + 1]?.s ?? 1e9));
  if (i < 0) return null;
  const b = blocos[i];
  const k = interpolate(t, [b.s - 0.1, b.s + 0.04], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', left: 140, width: 800, top: yAt(t), textAlign: 'center', whiteSpace: 'nowrap',
      transform: `translateY(calc(-50% + ${(1 - k) * 10}px))`, opacity: k,
      fontFamily: 'Sora', fontWeight: 800, fontSize: 52, lineHeight: 1.12, letterSpacing: '-0.01em', color: '#fff',
      WebkitTextStroke: '8px #000', paintOrder: 'stroke fill', filter: 'drop-shadow(0 3px 6px rgba(0,0,0,0.45))'}}>
      {b.texto}
    </div>
  );
};
// yAt(t): 1490 dentro da moldura; 1505 na tela cheia; nunca devolva um valor acima de 1510 (base do texto ≤ 1540)
```
Confira em um still: nenhum bloco passa de 800 px, nenhum cobre o queixo, nenhuma palavra falada ficou sem legenda.


---

## (f) Os efeitos sonoros

**Onde entram**
- na **virada** (um tom cristalino ou aéreo, ou nenhum: o estalo de dedos da gravação já é o som);
- na **entrada das peças-chave**: uma por batida importante, não uma por objeto;
- na **virada de ideia** (o "uau", o erro que aparece, o certo que acende);
- no **destaque final** (o resumo que assenta).

**Nunca:** nos 2 primeiros segundos; em cima de um som que a gravação já tem (estalo de dedos, palmas); em cima de uma palavra-chave (o efeito entra ~0,04 s **antes** da palavra, baixo, ou logo depois do início dela).

**Como soam**
- **tonais, curtos e discretos**: tom de madeira, "pop" macio, toque de vidro, tom grave de assentar. Volume **0,15–0,4** (a voz sempre manda; os mais frequentes ficam em 0,15–0,2);
- **≥ 1,5 s entre si** e **no máximo ~8 na explicação inteira**; cada um é um arquivo diferente;
- **sem sino, sem ruído branco, sem "risco de papel", sem chiado, sem whoosh de biblioteca**;
- **música de batida: não.** Se o aluno mandar uma trilha, ela entra só durante a explicação e bem baixa: **~−30 dB nas pausas e ~−40 dB sob a fala** (`volume` = 0,0316 e 0,01).

**Licença (obrigatório).** Não inclua arquivos de bibliotecas pagas e não copie som de vídeo de ninguém. Gere os sons do zero (receita abaixo: seno + envelope + passa-baixa, 100% seu) ou baixe de fontes livres, conferindo a licença de cada arquivo (ex.: Freesound filtrando por "Creative Commons 0"). Guarde a origem de cada som em `public/sfx/LICENCAS.txt`.

**Como entram no Remotion**
```tsx
type Sfx = {t: number; src: string; vol: number; rate?: number};       // t em segundos
export const Sfxs: React.FC<{lista: Sfx[]}> = ({lista}) => (<>
  {lista.map((s, i) => (
    <Sequence key={i} from={Math.round(s.t * FPS)} layout="none">
      <Audio src={staticFile(`sfx/${s.src}`)} volume={s.vol} playbackRate={s.rate ?? 1} />
    </Sequence>
  ))}
</>);
// t vem das palavras: t = wordT('Bristol').s - 0.05   (NUNCA em segundos soltos)
```
Depois de renderizar, confira o conjunto: a voz continua inteligível em todos os cues, e o master fecha em −14 LUFS / pico ≤ −1,5 dBTP.

**Gerador (`public/sfx/gerar.sh`)**: funções para notas com ataque de 12 ms, decaimento exponencial e passa-baixa. Rode de dentro de `public/sfx`.
```sh
#!/bin/sh
set -e
atk() { echo "min(1,($1)/0.012)"; }
nota() { echo "sin(2*PI*$1*(t-$2))*exp(-$3*(t-$2))*gte(t,$2)*$(atk "t-$2")"; }     # nota freq início decaimento
gera() {                                                                              # gera nome duração "expressão" passa-baixa
  fade=$(awk "BEGIN{print $2-0.08}")
  ffmpeg -y -loglevel error -f lavfi -i "aevalsrc=exprs='$3':s=48000:d=$2" \
    -af "lowpass=f=$4,afade=t=out:st=$fade:d=0.08,volume=0.9" -ac 2 "$1.wav"
}

# --- Os sons do estilo Maquete (o papel de cada um; o "quando" está em exemplo/roteiro-cenas.md). Imite o PAPEL, não o arquivo de ninguém ---
gera congela 0.7 "0.5*sin(2*PI*(330*t-160*t*t))*exp(-4*t)*$(atk t)" 1400                                   # "Espera.": tom que desce, tudo congela        vol 0,22
gera rachar 0.5 "0.5*$(nota 220 0 10)+0.4*$(nota 164.81 0.12 9)" 1200                                      # a casa racha: duas notas descendo              vol 0,18
gera check 0.45 "0.45*$(nota 392 0 10)+0.4*$(nota 523.25 0.08 11)" 1800                                    # ✓ do item: duas notas leves subindo            vol 0,22
gera desliza 1.2 "0.4*sin(2*PI*(220*t+240*t*t))*exp(-1.6*t)*min(1,t/0.25)" 1600                             # a peça volta ao dono: subida lenta (pico em ~1 s)   vol 0,18
gera escudo 0.7 "0.4*$(nota 698.46 0 7)+0.2*$(nota 1396.9 0 9)" 2600                                         # o anel/escudo de latão assenta                  vol 0,22
gera carimbo 0.35 "0.8*$(nota 130 0 30)+0.35*$(nota 900 0 80)" 1800                                          # "tok" do item mais importante                   vol 0,30
gera luz 1.0 "0.3*$(nota 392 0 3.5)+0.28*$(nota 493.88 0.1 3.5)+0.25*$(nota 587.33 0.2 3.8)" 2200            # a janela acende                                 vol 0,20
gera selo 0.8 "0.7*$(nota 90 0 6)+0.25*$(nota 180 0 9)" 700                                                  # selo de cera: grave que assenta                vol 0,30
```
São **8 cues** na explicação inteira, **≥ 1,5 s** entre si e **nenhum nos 2 primeiros segundos** (o estalo de dedos da virada é o som real). O "desliza" tem ~1 s de subida: dispare-o 0,35 s **antes** da palavra para o pico cair quando a peça pousa.

---

## (g) A virada de figurino (opcional)

Sem este passo o estilo funciona do mesmo jeito: a virada muda só o **layout** (tela cheia → palco + moldura). Com ele, no mesmo instante a **roupa e o cenário** da pessoa também mudam, e o vídeo ganha o "uau" da transformação. Tem custo (créditos de uma IA de vídeo) e risco (a boca pode derivar); decida com o usuário.

1. **A peça de roupa:** gere uma imagem SÓ da roupa (manequim invisível, sem pessoa) e, opcionalmente, outra SÓ do cenário (a sala do aluno reestilizada, sem pessoa). Exemplo deste modelo: terno marinho aberto sobre camisa branca sem gravata, escritório de nogueira com livros e luminária verde (advogado); para outra área, a roupa realista dela.
2. **O vídeo:** numa IA de vídeo com vídeo-de-entrada e imagem de referência (ex.: Seedance 2.x), use a gravação do aluno e peça: "troque SOMENTE a roupa do apresentador, mantenha rosto, boca, gestos, enquadramento e cenário". Use **um trecho único e contínuo**: cada geração remonta o cenário de um jeito, então não costure duas. Se a saída vier ligeiramente mais curta (~1%), reajuste a duração para casar com o original.
3. **Confira a boca quadro a quadro** antes de usar. Onde a boca derivar, a pessoa **sai de quadro e a explicação toma a tela** (é a tela cheia); **nunca faça "colagem de boca"**.
4. **Onde o arquivo vai:** em `public/virada.mp4`, **da mesma gravação, do mesmo tamanho, 1080×1920, 30 fps** (a mesma linha do tempo do `cut.mp4`). A camada "antes" (a gravação original) fica por baixo da linha de luz; a "depois" (a troca) fica por cima, dentro da moldura. Sem o arquivo, a virada só muda o layout.
5. **Regras:** roupa **realista para a profissão** (médico = jaleco sobre pijama cirúrgico ou camisa, **nunca terno e gravata**) e **ombros na largura real** (ombro estreito faz "cabeçona"). Na tela, nunca o nome da IA de vídeo, nem "Dr.", nem número de conselho; se a pessoa não é daquela profissão, um selo discreto de "simulação" no topo.


---

### Checklist final do Maquete
- [ ] Cada item dito virou uma linha do documento (nome + ✓) **e** uma cena na mesa, na palavra (±0,15 s).
- [ ] O "Espera." congela objetos (não a câmera) e dessatura 50%.
- [ ] Um único acento: latão. Nenhum neon, nenhuma partícula.
- [ ] Nenhum número na tela que não tenha sido falado; sem marca; sem "Dr.".
- [ ] Moldura com a cabeça inteira, rosto em x = 540; legenda em uma linha, ≤ 800 px, base ≤ 1540; escondida durante a frase-lição.
- [ ] ≤ 8 SFX; −14 LUFS, pico ≤ −1,5 dBTP; BT.709.
