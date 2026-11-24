// O palco 3D de uma cena: céu (fundo HTML), luz do horário, névoa e a câmera que nunca para.
import React from 'react';
import {useThree} from '@react-three/fiber';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {CEUS, Ceu} from '../tema';
import {clamp01, easeInOut, lerp} from '../tempo';

/** enquadramento: olha para `alvo`, de `dist` metros, girando `yaw` graus em volta (0 = de frente, +z) e `pitch` graus acima */
export type Plano = {alvo: [number, number, number]; dist: number; yaw?: number; pitch?: number; fov?: number};
export type Movimento = {de: Plano; para?: Plano; a?: number; b?: number}; // a/b: quando o movimento começa e termina (s); padrão = a cena toda

const D2R = Math.PI / 180;
export const planoEm = (m: Movimento, t: number, ini: number, fim: number): Plano => {
  const para = m.para ?? m.de;
  const a = m.a ?? ini, b = m.b ?? fim;
  const k = easeInOut(clamp01((t - a) / Math.max(0.01, b - a)));
  const L = (x: number, y: number) => lerp(x, y, k);
  return {
    alvo: [L(m.de.alvo[0], para.alvo[0]), L(m.de.alvo[1], para.alvo[1]), L(m.de.alvo[2], para.alvo[2])],
    dist: L(m.de.dist, para.dist), yaw: L(m.de.yaw ?? 0, para.yaw ?? 0), pitch: L(m.de.pitch ?? 14, para.pitch ?? 14), fov: L(m.de.fov ?? 42, para.fov ?? 42),
  };
};

const Camera: React.FC<{p: Plano; t: number}> = ({p, t}) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  // "respiração": a câmera nunca fica parada de vez (deriva lenta de ~1°)
  const yaw = ((p.yaw ?? 0) + Math.sin(t * 0.35) * 0.8) * D2R, pitch = (p.pitch ?? 14) * D2R;
  const alvo = new THREE.Vector3(...p.alvo);
  const dir = new THREE.Vector3(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
  cam.position.copy(alvo).addScaledVector(dir, p.dist);
  cam.up.set(0, 1, 0); cam.lookAt(alvo);
  cam.fov = p.fov ?? 42; cam.near = 0.1; cam.far = 400; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
  return null;
};

// sol que acompanha o enquadramento (a sombra fica nítida onde a câmera olha)
const Sol: React.FC<{cor: string; i: number; alvo: [number, number, number]}> = ({cor, i, alvo}) => {
  const alvoObj = React.useMemo(() => new THREE.Object3D(), []);
  alvoObj.position.set(...alvo); alvoObj.updateMatrixWorld();
  return (<>
    <primitive object={alvoObj} />
    <directionalLight color={cor} intensity={i} position={[alvo[0] - 14, 26, alvo[2] + 18]} target={alvoObj} castShadow
      shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004} shadow-normalBias={0.02}
      shadow-camera-left={-22} shadow-camera-right={22} shadow-camera-top={22} shadow-camera-bottom={-22} shadow-camera-near={1} shadow-camera-far={90} />
  </>);
};

export const fundoCeu =(ceu: Ceu) => `linear-gradient(180deg, ${CEUS[ceu].topo} 0%, ${CEUS[ceu].base} 62%)`;

export const Palco: React.FC<{ceu: Ceu; plano: Plano; t: number; children: React.ReactNode}> = ({ceu, plano, t, children}) => {
  const c = CEUS[ceu];
  return (
    <ThreeCanvas width={1080} height={1920} dpr={1} shadows gl={{alpha: true, antialias: true}}
      style={{position: 'absolute', left: 0, top: 0}}
      onCreated={({gl}) => { gl.setClearColor(0x000000, 0); gl.toneMapping = THREE.NoToneMapping; }}>
      <Camera p={plano} t={t} />
      <fog attach="fog" args={[c.nevoa, 40, 140]} />
      <hemisphereLight args={[c.hemiC, c.hemiT, c.hemiI]} />
      <ambientLight intensity={0.25} />
      <Sol cor={c.sol} i={c.solI} alvo={plano.alvo} />
      {children}
    </ThreeCanvas>
  );
};
