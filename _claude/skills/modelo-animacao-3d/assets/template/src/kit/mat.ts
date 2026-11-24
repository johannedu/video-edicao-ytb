import * as THREE from 'three';
// Um material chapado (flat shading) por cor. NÃO use para peças que fazem fade: aí crie um material só daquela peça.
const cache = new Map<string, THREE.MeshStandardMaterial>();
export const mat = (cor: string, emissivo?: string) => {
  const k = cor + (emissivo ?? '');
  let m = cache.get(k);
  if (!m) {
    m = new THREE.MeshStandardMaterial({color: cor, roughness: 0.92, metalness: 0, flatShading: true});
    if (emissivo) { m.emissive = new THREE.Color(emissivo); m.emissiveIntensity = 0.9; }
    cache.set(k, m);
  }
  return m;
};
/** gerador pseudo-aleatório com semente (o mesmo vídeo sempre igual) */
export const rnd = (seed: number) => () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
