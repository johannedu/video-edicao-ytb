// Peças do mundo low-poly. Tudo em metros, chão em y = 0, frente para +z (onde a câmera costuma estar).
// Monte cada cena juntando estas peças; crie peças novas no MESMO jeito (caixas, prismas, icosaedros, cores chapadas).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {mat, rnd} from './mat';
import {C} from '../tema';
import {FONTE} from '../tema';

type V3 = [number, number, number];
type Base = {pos?: V3; rot?: number; esc?: number};
const G: React.FC<Base & {children: React.ReactNode}> = ({pos = [0, 0, 0], rot = 0, esc = 1, children}) => (
  <group position={pos} rotation={[0, (rot * Math.PI) / 180, 0]} scale={esc}>{children}</group>
);
const Caixa: React.FC<{p: V3; s: V3; cor: string; sombra?: boolean; emis?: string}> = ({p, s, cor, sombra = true, emis}) => (
  <mesh position={p} castShadow={sombra} receiveShadow material={mat(cor, emis)}><boxGeometry args={s} /></mesh>
);

/** texto em textura (placas, fachadas, telas). Fonte já carregada pelo Edicao antes do primeiro quadro. */
export const useTextura = (desenha: (g: CanvasRenderingContext2D, w: number, h: number) => void, w = 1024, h = 256, deps: unknown[] = []) =>
  useMemo(() => {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    desenha(c.getContext('2d')!, w, h);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

// ---------- chão e rua ----------
export const Chao: React.FC<{cor?: string; tam?: number}> = ({cor = C.grama, tam = 200}) => (
  <mesh rotation-x={-Math.PI / 2} receiveShadow material={mat(cor)}><planeGeometry args={[tam, tam]} /></mesh>
);
/** rua reta ao longo de x (comprimento comp), com faixa tracejada e calçadas dos dois lados */
export const Rua: React.FC<Base & {comp?: number; larg?: number; calcada?: number}> = ({comp = 60, larg = 6, calcada = 2.2, ...b}) => (
  <G {...b}>
    <Caixa p={[0, 0.01, 0]} s={[comp, 0.02, larg]} cor={C.asfalto} sombra={false} />
    {Array.from({length: Math.floor(comp / 3)}, (_, i) => (
      <Caixa key={i} p={[-comp / 2 + 1.5 + i * 3, 0.025, 0]} s={[1.5, 0.01, 0.16]} cor={C.faixa} sombra={false} />
    ))}
    {[-1, 1].map((l) => (<group key={l}>
      <Caixa p={[0, 0.08, l * (larg / 2 + 0.1)]} s={[comp, 0.16, 0.2]} cor={C.meioFio} />
      <Caixa p={[0, 0.07, l * (larg / 2 + 0.2 + calcada / 2)]} s={[comp, 0.14, calcada]} cor={C.calcada} sombra={false} />
    </group>))}
  </G>
);

// ---------- natureza ----------
export const Arvore: React.FC<Base & {alt?: number; semente?: number}> = ({alt = 3, semente = 1, ...b}) => {
  const r = rnd(semente * 97 + 3);
  const copas = useMemo(() => [0, 1].map(() => [(r() - 0.5) * 0.6, alt * (0.62 + r() * 0.18), (r() - 0.5) * 0.5, 0.8 + r() * 0.5] as const), [semente, alt]);
  return (
    <G {...b}>
      <mesh position={[0, alt * 0.3, 0]} castShadow material={mat(C.tronco)}><cylinderGeometry args={[0.12, 0.16, alt * 0.6, 6]} /></mesh>
      {copas.map(([x, y, z, s], i) => (
        <mesh key={i} position={[x, y, z]} castShadow material={mat(i ? C.folha2 : C.folha)}><icosahedronGeometry args={[s * alt * 0.32, 0]} /></mesh>
      ))}
    </G>
  );
};
export const Arbusto: React.FC<Base & {semente?: number}> = ({semente = 1, ...b}) => (
  <G {...b}><mesh position={[0, 0.3, 0]} castShadow material={mat(semente % 2 ? C.folha : C.folha2)}><icosahedronGeometry args={[0.45, 0]} /></mesh></G>
);
export const Nuvem: React.FC<Base> = (b) => (
  <G {...b}>
    {[[0, 0, 0, 1.4], [1.3, -0.2, 0.1, 1], [-1.3, -0.25, 0, 0.95], [0.5, 0.45, -0.2, 0.9]].map(([x, y, z, s], i) => (
      <mesh key={i} position={[x, y, z]} material={mat(C.nuvem)}><icosahedronGeometry args={[s, 0]} /></mesh>
    ))}
  </G>
);

// ---------- construções ----------
/** prédio de fundo: bloco com faixas de janela */
export const Predio: React.FC<Base & {larg?: number; alt?: number; prof?: number; cor?: string}> = ({larg = 6, alt = 18, prof = 6, cor = C.predios[0], ...b}) => (
  <G {...b}>
    <Caixa p={[0, alt / 2, 0]} s={[larg, alt, prof]} cor={cor} />
    {Array.from({length: Math.floor(alt / 1.6) - 1}, (_, i) => (
      <Caixa key={i} p={[0, 1.4 + i * 1.6, prof / 2 + 0.01]} s={[larg * 0.92, 0.42, 0.02]} cor={'#7FA3B8'} sombra={false} />
    ))}
  </G>
);
/** anel de prédios ao fundo (dá a "cidade" sem custo) */
export const Cidade: React.FC<{raio?: number; n?: number; semente?: number; centro?: V3}> = ({raio = 45, n = 22, semente = 7, centro = [0, 0, 0]}) => {
  const r = rnd(semente);
  const itens = useMemo(() => Array.from({length: n}, (_, i) => {
    const a = (i / n) * Math.PI * 2 + r() * 0.2, d = raio + r() * 10;
    return {x: Math.cos(a) * d, z: Math.sin(a) * d, alt: 10 + r() * 22, larg: 5 + r() * 4, cor: C.predios[Math.floor(r() * C.predios.length)], rot: -a * 57.3};
  }), [raio, n, semente]);
  return <group position={centro}>{itens.map((p, i) => <Predio key={i} pos={[p.x, 0, p.z]} rot={p.rot + 90} larg={p.larg} alt={p.alt} cor={p.cor} />)}</group>;
};
/** casinha: paredes + telhado de duas águas */
export const Casa: React.FC<Base & {larg?: number; prof?: number; alt?: number; cor?: string; telhado?: string; luz?: boolean}> = ({larg = 6, prof = 5, alt = 3, cor = C.parede, telhado = C.telhado, luz = false, ...b}) => {
  const roof = useMemo(() => {
    const s = new THREE.Shape(); s.moveTo(-larg / 2 - 0.3, 0); s.lineTo(larg / 2 + 0.3, 0); s.lineTo(0, 1.6); s.closePath();
    const g = new THREE.ExtrudeGeometry(s, {depth: prof + 0.6, bevelEnabled: false}); g.translate(0, 0, -(prof + 0.6) / 2); return g;
  }, [larg, prof]);
  return (
    <G {...b}>
      <Caixa p={[0, alt / 2, 0]} s={[larg, alt, prof]} cor={cor} />
      <mesh geometry={roof} position={[0, alt, 0]} castShadow material={mat(telhado)} />
      <Caixa p={[0, 0.95, prof / 2 + 0.02]} s={[0.9, 1.9, 0.05]} cor={C.porta} />
      {[-1, 1].map((l) => <Caixa key={l} p={[l * larg * 0.3, 1.6, prof / 2 + 0.02]} s={[1, 0.9, 0.05]} cor={luz ? C.vidroNoite : C.vidro} emis={luz ? C.vidroNoite : undefined} />)}
    </G>
  );
};
/** fachada de loja/escritório com placa de texto (ex.: "ADVOCACIA", "FARMÁCIA", "MERCADINHO") */
export const Fachada: React.FC<Base & {texto: string; larg?: number; alt?: number; prof?: number; cor?: string; corPlaca?: string; corTexto?: string; toldo?: string | null; fechada?: boolean}> = ({
  texto, larg = 8, alt = 4, prof = 5, cor = '#1E5A4C', corPlaca = '#1E5A4C', corTexto = '#F4EBD0', toldo = null, fechada = false, ...b
}) => {
  const tx = useTextura((g, w, h) => {
    g.fillStyle = corPlaca; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 8; g.strokeRect(14, 14, w - 28, h - 28);
    g.fillStyle = corTexto; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `800 ${Math.min(150, (w * 1.5) / Math.max(4, texto.length))}px ${FONTE}`;
    g.fillText(texto.toUpperCase(), w / 2, h / 2 + 6);
  }, 1024, 220, [texto, corPlaca, corTexto]);
  return (
    <G {...b}>
      <Caixa p={[0, alt / 2, 0]} s={[larg, alt, prof]} cor={cor} />
      <mesh position={[0, alt - 0.6, prof / 2 + 0.03]}><planeGeometry args={[larg * 0.78, larg * 0.78 * (220 / 1024)]} /><meshBasicMaterial map={tx} toneMapped={false} /></mesh>
      {/* vitrine e porta (ou porta de aço fechada) */}
      <Caixa p={[-larg * 0.15, 1.3, prof / 2 + 0.02]} s={[larg * 0.55, 2.1, 0.05]} cor={fechada ? '#B9BEC4' : C.vidro} />
      {fechada && Array.from({length: 9}, (_, i) => <Caixa key={i} p={[-larg * 0.15, 0.35 + i * 0.22, prof / 2 + 0.05]} s={[larg * 0.55, 0.03, 0.02]} cor={'#9AA0A7'} sombra={false} />)}
      <Caixa p={[larg * 0.3, 1.05, prof / 2 + 0.02]} s={[1, 2.1, 0.05]} cor={fechada ? '#9AA0A7' : '#DCE6EA'} />
      {toldo && Array.from({length: 8}, (_, i) => (
        <mesh key={i} position={[-larg / 2 + larg / 16 + (i * larg) / 8, alt - 1.45, prof / 2 + 0.55]} rotation-x={0.5} castShadow material={mat(i % 2 ? '#FFFFFF' : toldo)}>
          <boxGeometry args={[larg / 8, 0.06, 1.2]} />
        </mesh>
      ))}
    </G>
  );
};
export const Poste: React.FC<Base & {alt?: number}> = ({alt = 6, ...b}) => (
  <G {...b}>
    <mesh position={[0, alt / 2, 0]} castShadow material={mat('#8C7A66')}><cylinderGeometry args={[0.09, 0.12, alt, 6]} /></mesh>
    <Caixa p={[0, alt - 0.4, 0]} s={[1.6, 0.1, 0.1]} cor={'#8C7A66'} />
  </G>
);
export const Torre: React.FC<Base & {alt?: number}> = ({alt = 16, ...b}) => (
  <G {...b}>
    {[-1, 1].map((l) => <mesh key={l} position={[l * 0.5, alt / 2, 0]} rotation-z={l * -0.05} material={mat(l > 0 ? '#D94040' : '#EDEDED')}><boxGeometry args={[0.12, alt, 0.12]} /></mesh>)}
    {Array.from({length: 6}, (_, i) => <Caixa key={i} p={[0, 2 + i * (alt / 7), 0]} s={[1.1 - i * 0.08, 0.08, 0.08]} cor={i % 2 ? '#D94040' : '#EDEDED'} sombra={false} />)}
  </G>
);

// ---------- interior (casa de bonecas: sem parede da frente) ----------
export const Sala: React.FC<Base & {larg?: number; prof?: number; alt?: number; parede?: string; luz?: boolean; janelaNoite?: boolean}> = ({
  larg = 8, prof = 6, alt = 3.2, parede = '#E8E2CF', luz = false, janelaNoite = false, ...b
}) => (
  <G {...b}>
    {/* piso de tábuas */}
    <Caixa p={[0, 0.05, 0]} s={[larg, 0.1, prof]} cor={C.piso} sombra={false} />
    {Array.from({length: Math.floor(larg / 0.7)}, (_, i) => <Caixa key={i} p={[-larg / 2 + 0.7 * (i + 1), 0.105, 0]} s={[0.03, 0.01, prof]} cor={C.pisoJunta} sombra={false} />)}
    {/* paredes do fundo e da esquerda */}
    <Caixa p={[0, alt / 2, -prof / 2]} s={[larg, alt, 0.15]} cor={parede} />
    <Caixa p={[-larg / 2, alt / 2, 0]} s={[0.15, alt, prof]} cor={parede} />
    <Caixa p={[larg * 0.18, alt * 0.58, -prof / 2 + 0.09]} s={[1.8, 1.1, 0.04]} cor={janelaNoite ? '#1D2B4D' : '#A9D6EE'} />
    {/* tapete, sofá, poltrona, luminária */}
    <mesh position={[0, 0.115, 0.4]} rotation-x={-Math.PI / 2} receiveShadow material={mat(C.tapete)}><circleGeometry args={[1.6, 10]} /></mesh>
    <group position={[-1.2, 0, -prof / 2 + 0.75]}>
      <Caixa p={[0, 0.35, 0]} s={[2.6, 0.5, 0.95]} cor={'#3F7FA3'} />
      <Caixa p={[0, 0.85, -0.38]} s={[2.6, 0.7, 0.2]} cor={'#3F7FA3'} />
      {[-1, 1].map((l) => <Caixa key={l} p={[l * 1.25, 0.6, 0]} s={[0.2, 0.55, 0.95]} cor={'#356E8F'} />)}
    </group>
    <group position={[2.4, 0, -0.4]} rotation-y={-0.6}>
      <Caixa p={[0, 0.35, 0]} s={[1.1, 0.5, 1]} cor={'#A0643A'} />
      <Caixa p={[0, 0.85, -0.42]} s={[1.1, 0.7, 0.18]} cor={'#A0643A'} />
    </group>
    <mesh position={[0, alt - 0.8, 0.2]} material={mat(luz ? '#FFE7A8' : '#E9E4DA', luz ? '#FFD27A' : undefined)}><coneGeometry args={[0.45, 0.35, 8, 1, true]} /></mesh>
    <Caixa p={[0, alt - 0.3, 0.2]} s={[0.02, 0.6, 0.02]} cor={'#555555'} sombra={false} />
    {luz && <pointLight position={[0, alt - 1.1, 0.2]} intensity={6} distance={7} color={'#FFD9A0'} />}
  </G>
);

// ---------- objetos ----------
/** o "kit": mochila/caixa vermelha com faixas amarelas (troque as cores para o objeto do seu tema) */
export const Kit: React.FC<Base & {aberto?: number; cor?: string; faixa?: string}> = ({aberto = 0, cor = '#C8202A', faixa = '#F2C318', ...b}) => (
  <G {...b}>
    <Caixa p={[0, 0.42, 0]} s={[0.9, 0.84, 0.6]} cor={cor} />
    <Caixa p={[0, 0.5, 0.305]} s={[0.92, 0.07, 0.02]} cor={faixa} sombra={false} />
    <Caixa p={[0, 0.3, 0.305]} s={[0.6, 0.05, 0.02]} cor={faixa} sombra={false} />
    <group position={[0, 0.84, -0.3]} rotation-x={-aberto * 1.6}><Caixa p={[0, 0.03, 0.3]} s={[0.92, 0.07, 0.62]} cor={'#A8161F'} /></group>
  </G>
);
/** pino de mapa low-poly */
export const PinMapa: React.FC<Base & {cor?: string}> = ({cor = '#E0262E', ...b}) => (
  <G {...b}>
    <mesh position={[0, 2.2, 0]} castShadow material={mat(cor)}><icosahedronGeometry args={[1, 1]} /></mesh>
    <mesh position={[0, 0.9, 0]} rotation-x={Math.PI} castShadow material={mat(cor)}><coneGeometry args={[0.72, 1.7, 8]} /></mesh>
    <mesh position={[0, 2.25, 0.86]} material={mat('#FFFFFF')}><circleGeometry args={[0.34, 12]} /></mesh>
  </G>
);
/** mesa simples (escritório) */
export const Mesa: React.FC<Base & {larg?: number}> = ({larg = 2.2, ...b}) => (
  <G {...b}>
    <Caixa p={[0, 0.76, 0]} s={[larg, 0.07, 1]} cor={'#5B3A22'} />
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([x, z], i) => <Caixa key={i} p={[x * (larg / 2 - 0.08), 0.37, z * 0.42]} s={[0.07, 0.74, 0.07]} cor={'#3E2716'} />)}
  </G>
);
/** estante de livros (fundo de escritório) */
export const Estante: React.FC<Base> = (b) => {
  const r = rnd(11);
  const livros = useMemo(() => Array.from({length: 4 * 9}, () => ['#B23A3A', '#2E5E8C', '#3C8A5A', '#C9A23A', '#6B4C9A'][Math.floor(r() * 5)]), []);
  return (
    <G {...b}>
      <Caixa p={[0, 1.1, 0]} s={[1.8, 2.2, 0.4]} cor={'#6A4428'} />
      {livros.map((c, i) => <Caixa key={i} p={[-0.72 + (i % 9) * 0.18, 0.4 + Math.floor(i / 9) * 0.5, 0.12]} s={[0.14, 0.38, 0.22]} cor={c} sombra={false} />)}
    </G>
  );
};
