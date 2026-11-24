// Paleta do estilo Animação 3D: mundo de brinquedo low-poly, cores chapadas e alegres, HUD branco de contorno preto.
export const C = {
  // mundo
  grama: '#79C850', gramaEscura: '#5FB03E', terra: '#B98A5A',
  asfalto: '#5D6168', faixa: '#F2F2EC', meioFio: '#C9C4B8', calcada: '#DCD6C8',
  parede: '#EFE7D4', paredeSombra: '#D9CFB8', telhado: '#C8472F', telhadoEscuro: '#A5372A',
  piso: '#C98A55', pisoJunta: '#A86E40', tapete: '#D9B65A',
  folha: '#53B33F', folha2: '#3F9C34', tronco: '#7A5233',
  vidro: '#9FC9E0', vidroNoite: '#FFD98A', porta: '#7A5233',
  predios: ['#CFE3D8', '#E8D9C6', '#BFD6E6', '#E3E0D3', '#D6CDE3'],
  nuvem: '#FFFFFF',
  // HUD
  tinta: '#121212', papel: '#FFFFFF', amarelo: '#FFD21F', vermelho: '#E5383B', verde: '#27B26B', azul: '#2F6FE4',
  laranja: '#F59E2B', cinza: '#8A8F98',
};
export const PELES = ['#8D5A3B', '#C68B5E', '#E8B48C', '#6B4329', '#F1C9A5'];
export const CAMISAS = ['#8EDB3C', '#F28C28', '#3D7DD8', '#E5383B', '#9B59B6', '#F2C318', '#1FB5A8'];

export type Ceu = 'dia' | 'tarde' | 'noite' | 'chuva' | 'interior';
export const CEUS: Record<Ceu, {topo: string; base: string; sol: string; solI: number; hemiC: string; hemiT: string; hemiI: number; nevoa: string}> = {
  dia:      {topo: '#6FBDEB', base: '#D3ECF7', sol: '#FFF6E8', solI: 2.5, hemiC: '#FFFFFF', hemiT: '#A9C79A', hemiI: 1.15, nevoa: '#D3ECF7'},
  tarde:    {topo: '#7E8FC9', base: '#F7C58F', sol: '#FFC98F', solI: 2.2, hemiC: '#FFE2C2', hemiT: '#8F7F70', hemiI: 0.95, nevoa: '#F3CFA3'},
  noite:    {topo: '#16213F', base: '#38507F', sol: '#A9BBFF', solI: 0.8, hemiC: '#6F84C2', hemiT: '#1F2438', hemiI: 0.75, nevoa: '#2E4170'},
  chuva:    {topo: '#77818E', base: '#B4BCC5', sol: '#E3E8EE', solI: 1.1, hemiC: '#D2D9E1', hemiT: '#5E6770', hemiI: 1.0, nevoa: '#A9B2BC'},
  interior: {topo: '#EDE4D2', base: '#F6EFE2', sol: '#FFF1DC', solI: 2.0, hemiC: '#FFFFFF', hemiT: '#C9A27A', hemiI: 1.1, nevoa: '#F1E8D8'},
};
export const FONTE = 'Creato';
