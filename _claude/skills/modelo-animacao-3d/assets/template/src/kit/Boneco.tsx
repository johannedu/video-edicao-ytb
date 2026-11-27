// O boneco do estilo: cabeção cúbico, olhos de ponto, bochecha rosada, corpo de blocos. Sem marca, sem rosto real.
// Unidades em metros: o boneco adulto tem ~1,6 m. Ele anda, gesticula e pisca; tudo pelo tempo t (segundos).
import React from 'react';
import {mat} from './mat';
import {clamp01, easeInOut, lerp} from '../tempo';

export type Pose = 'parado' | 'acena' | 'comemora' | 'pensa' | 'coca' | 'aponta' | 'segura' | 'preocupado' | 'celular' | 'bracos-abertos';
type Juntas = {be: [number, number]; bd: [number, number]; cab: [number, number, number]; tronco: number};
// [rotação para frente (x), abertura (z)] de cada braço; cabeça [x, y, z]; tronco inclina (x)
const POSES: Record<Pose, Juntas> = {
  parado:          {be: [0, 0.12],    bd: [0, -0.12],    cab: [0, 0, 0],          tronco: 0},
  acena:           {be: [0, 0.12],    bd: [0, -2.7],     cab: [0, 0, 0.08],       tronco: 0},
  comemora:        {be: [0, 2.75],    bd: [0, -2.75],    cab: [-0.15, 0, 0],      tronco: -0.04},
  pensa:           {be: [-0.5, 0.35], bd: [-2.45, -0.45], cab: [0.06, 0, 0.16],   tronco: 0},
  coca:            {be: [0, 0.12],    bd: [-2.7, -0.9],  cab: [0.1, 0, 0.18],     tronco: 0},
  aponta:          {be: [0, 0.12],    bd: [-1.55, -0.1], cab: [0, -0.1, 0],       tronco: 0},
  segura:          {be: [-1.15, 0.12], bd: [-1.15, -0.12], cab: [0.18, 0, 0],     tronco: 0.03},
  preocupado:      {be: [-0.35, 0.45], bd: [-0.35, -0.45], cab: [0.2, 0, -0.05],  tronco: 0.05},
  celular:         {be: [0, 0.12],    bd: [-1.7, 0.35],  cab: [0.32, 0, 0],       tronco: 0.04},
  'bracos-abertos': {be: [-0.3, 1.1], bd: [-0.3, -1.1],  cab: [-0.08, 0, 0],      tronco: 0},
};

export type Gesto = {t: number; pose: Pose};
export type Anda = {de: [number, number]; para: [number, number]; a: number; b: number};
export type BonecoProps = {
  t: number;
  pos?: [number, number, number];
  rot?: number;               // para onde olha, em graus (0 = para a câmera de frente, +z)
  camisa?: string; calca?: string; pele?: string; cabelo?: string; sapato?: string;
  roupa?: 'camiseta' | 'terno' | 'vestido';
  penteado?: 'curto' | 'coque' | 'careca' | 'grisalho' | 'longo';
  escala?: number;            // criança 0,7 · idoso 0,95
  gestos?: Gesto[];           // poses no tempo (troca em 0,25 s)
  anda?: Anda;                // caminhada de um ponto a outro do chão (x, z)
  semente?: number;           // desencontra o piscar e a respiração entre bonecos
  segurando?: 'celular' | 'maleta' | 'teste' | null;
  gravida?: number;           // barriga de grávida: 0 = nenhuma, 1 = barriga grande
  colo?: 'bebe' | null;       // bebê no colo (use com a pose 'segura')
};

/** bebê enrolado na mantinha (no colo ou no berço) */
export const Bebe: React.FC<{pos?: [number, number, number]; rot?: number; pele?: string; manta?: string; esc?: number}> = ({pos = [0, 0, 0], rot = 0, pele = '#C68B5E', manta = '#F6E7C8', esc = 1}) => (
  <group position={pos} rotation={[0, (rot * Math.PI) / 180, 0]} scale={esc}>
    <mesh castShadow material={mat(manta)}><boxGeometry args={[0.34, 0.17, 0.2]} /></mesh>
    <mesh position={[0.2, 0.03, 0]} castShadow material={mat(pele)}><boxGeometry args={[0.15, 0.15, 0.15]} /></mesh>
    {[-1, 1].map((l) => <mesh key={l} position={[0.2 + 0.035 * l, 0.04, 0.077]} material={mat('#141414')}><boxGeometry args={[0.025, 0.03, 0.005]} /></mesh>)}
    <mesh position={[0.2, 0.0, 0.077]} material={mat('#F08A8A')}><boxGeometry args={[0.1, 0.02, 0.004]} /></mesh>
    <mesh position={[0.2, 0.12, 0]} material={mat('#8FC7EA')}><boxGeometry args={[0.16, 0.04, 0.16]} /></mesh>
  </group>
);

const poseEm = (t: number, gestos: Gesto[] | undefined): Juntas => {
  if (!gestos?.length) return POSES.parado;
  let atual = POSES.parado, ant = POSES.parado, desde = -99;
  for (const g of gestos) { if (g.t <= t) { ant = atual; atual = POSES[g.pose]; desde = g.t; } }
  const k = easeInOut(clamp01((t - desde) / 0.25));
  const m = (a: number, b: number) => lerp(a, b, k);
  return {
    be: [m(ant.be[0], atual.be[0]), m(ant.be[1], atual.be[1])],
    bd: [m(ant.bd[0], atual.bd[0]), m(ant.bd[1], atual.bd[1])],
    cab: [m(ant.cab[0], atual.cab[0]), m(ant.cab[1], atual.cab[1]), m(ant.cab[2], atual.cab[2])],
    tronco: m(ant.tronco, atual.tronco),
  };
};

export const Boneco: React.FC<BonecoProps> = ({
  t, pos = [0, 0, 0], rot = 0, camisa = '#8EDB3C', calca = '#24324F', pele = '#8D5A3B', cabelo = '#1E1A17', sapato = '#F4F4F4',
  roupa = 'camiseta', penteado = 'curto', escala = 1, gestos, anda, semente = 1, segurando = null, gravida = 0, colo = null,
}) => {
  // posição e direção (caminhada)
  let x = pos[0], z = pos[2], ry = (rot * Math.PI) / 180, andando = 0;
  if (anda) {
    const k = clamp01((t - anda.a) / (anda.b - anda.a));
    const kk = easeInOut(k);
    x = lerp(anda.de[0], anda.para[0], kk); z = lerp(anda.de[1], anda.para[1], kk);
    if (k > 0 && k < 1) { andando = Math.min(1, Math.sin(k * Math.PI) * 3); ry = Math.atan2(anda.para[0] - anda.de[0], anda.para[1] - anda.de[1]); }
  }
  const j = poseEm(t, gestos);
  const passo = Math.sin(t * 10) * 0.55 * andando;
  const respira = Math.sin(t * 2.2 + semente) * 0.012;
  const acenando = gestos?.length && [...gestos].reverse().find((g) => g.t <= t)?.pose === 'acena' ? Math.sin(t * 9) * 0.35 : 0;
  const comemorando = gestos?.length && [...gestos].reverse().find((g) => g.t <= t)?.pose === 'comemora' ? Math.abs(Math.sin(t * 7)) * 0.06 : 0;
  const pisca = ((t + semente * 1.37) % 3.4) < 0.1 ? 0.12 : 1;

  const corTronco = roupa === 'terno' ? '#1F2A44' : camisa;
  const corPerna = roupa === 'vestido' ? camisa : calca;
  const H = {perna: 0.6, tronco: 0.52, cabeca: 0.5};
  const yQuadril = H.perna, yOmbro = H.perna + H.tronco - 0.06;

  return (
    <group position={[x, pos[1] + Math.abs(passo) * 0.04 + comemorando, z]} rotation={[0, ry, 0]} scale={escala}>
      {/* pernas */}
      {[-1, 1].map((l) => (
        <group key={l} position={[0.11 * l, yQuadril, 0]} rotation={[passo * l, 0, 0]}>
          <mesh position={[0, -H.perna / 2, 0]} castShadow material={mat(corPerna)}><boxGeometry args={[0.17, H.perna, 0.2]} /></mesh>
          <mesh position={[0, -H.perna + 0.04, 0.04]} castShadow material={mat(sapato)}><boxGeometry args={[0.19, 0.09, 0.28]} /></mesh>
        </group>
      ))}
      {/* tronco */}
      <group position={[0, yQuadril, 0]} rotation={[j.tronco, 0, 0]}>
        <mesh position={[0, H.tronco / 2 + respira, 0]} castShadow material={mat(corTronco)}>
          <boxGeometry args={[0.46, H.tronco, 0.3]} />
        </mesh>
        {gravida > 0.01 && <mesh position={[0, 0.17, 0.15 + 0.05 * gravida]} scale={[0.9 + 0.2 * gravida, 0.8 + 0.2 * gravida, gravida]} castShadow material={mat(corTronco)}><icosahedronGeometry args={[0.2, 1]} /></mesh>}
        {colo === 'bebe' && <Bebe pos={[0, yOmbro - yQuadril - 0.2, 0.34]}  />}
        {roupa === 'vestido' && <mesh position={[0, 0.02, 0]} castShadow material={mat(camisa)}><boxGeometry args={[0.52, 0.22, 0.36]} /></mesh>}
        {roupa === 'terno' && (<>
          <mesh position={[0, H.tronco - 0.14, 0.152]} material={mat('#FFFFFF')}><boxGeometry args={[0.14, 0.24, 0.01]} /></mesh>
          <mesh position={[0, H.tronco - 0.16, 0.16]} material={mat('#B0263A')}><boxGeometry args={[0.05, 0.2, 0.01]} /></mesh>
        </>)}
        {/* braços (pivô no ombro) */}
        {([[-1, j.be], [1, j.bd]] as const).map(([l, b]) => (
          <group key={l} position={[0.3 * l, yOmbro - yQuadril, 0]}
            rotation={[b[0] - passo * l * 0.8 * (1 - Math.abs(b[0]) / 2), 0, b[1] + (l === 1 ? acenando : 0)]}>
            <mesh position={[0, -0.24, 0]} castShadow material={mat(corTronco)}><boxGeometry args={[0.14, 0.48, 0.16]} /></mesh>
            <mesh position={[0, -0.5, 0]} castShadow material={mat(pele)}><boxGeometry args={[0.12, 0.1, 0.13]} /></mesh>
            {l === 1 && segurando === 'celular' && <mesh position={[0, -0.56, 0.06]} rotation={[0.3, 0, 0]} material={mat('#1B1B1F')}><boxGeometry args={[0.1, 0.18, 0.02]} /></mesh>}
            {l === 1 && segurando === 'teste' && (<group position={[0, -0.58, 0.07]} rotation={[0.3, 0, 0]}>
              <mesh material={mat('#FFFFFF')}><boxGeometry args={[0.05, 0.22, 0.03]} /></mesh>
              <mesh position={[0, 0.06, 0.016]} material={mat('#3D7DD8')}><boxGeometry args={[0.03, 0.06, 0.005]} /></mesh>
            </group>)}
            {l === 1 && segurando === 'maleta' && <mesh position={[0, -0.66, 0]} castShadow material={mat('#6A4428')}><boxGeometry args={[0.1, 0.24, 0.34]} /></mesh>}
          </group>
        ))}
        {/* cabeça */}
        <group position={[0, H.tronco + 0.02, 0]} rotation={j.cab}>
          <mesh position={[0, H.cabeca / 2, 0]} castShadow material={mat(pele)}><boxGeometry args={[0.5, H.cabeca, 0.46]} /></mesh>
          {/* olhos (piscam), brilho, bochechas, boca */}
          {[-1, 1].map((l) => (
            <group key={l}>
              <mesh position={[0.11 * l, 0.27, 0.232]} scale={[1, pisca, 1]} material={mat('#141414')}><boxGeometry args={[0.07, 0.085, 0.01]} /></mesh>
              <mesh position={[0.11 * l + 0.015, 0.29, 0.238]} scale={[1, pisca, 1]} material={mat('#FFFFFF')}><boxGeometry args={[0.022, 0.022, 0.005]} /></mesh>
              <mesh position={[0.18 * l, 0.17, 0.232]} material={mat('#F08A8A')}><boxGeometry args={[0.07, 0.035, 0.005]} /></mesh>
            </group>
          ))}
          <mesh position={[0, 0.13, 0.232]} material={mat('#5A2A22')}><boxGeometry args={[0.07, 0.022, 0.008]} /></mesh>
          {/* cabelo */}
          {penteado !== 'careca' && (<>
            <mesh position={[0, H.cabeca + 0.03, -0.01]} castShadow material={mat(penteado === 'grisalho' ? '#CFCFCF' : cabelo)}><boxGeometry args={[0.54, 0.12, 0.5]} /></mesh>
            <mesh position={[0, H.cabeca * 0.62, -0.2]} castShadow material={mat(penteado === 'grisalho' ? '#CFCFCF' : cabelo)}><boxGeometry args={[0.54, H.cabeca * 0.6, 0.12]} /></mesh>
            <mesh position={[-0.16, H.cabeca - 0.02, 0.2]} material={mat(penteado === 'grisalho' ? '#CFCFCF' : cabelo)}><boxGeometry args={[0.24, 0.08, 0.08]} /></mesh>
          </>)}
          {penteado === 'coque' && <mesh position={[0, H.cabeca + 0.14, -0.1]} castShadow material={mat(cabelo)}><boxGeometry args={[0.2, 0.16, 0.2]} /></mesh>}
          {penteado === 'longo' && <mesh position={[0, H.cabeca * 0.3, -0.2]} castShadow material={mat(cabelo)}><boxGeometry args={[0.56, H.cabeca * 0.9, 0.14]} /></mesh>}
        </group>
      </group>
    </group>
  );
};
