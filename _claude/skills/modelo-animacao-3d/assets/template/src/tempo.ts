// Tempo: tudo é dito em SEGUNDOS da narração. As cenas, os textos e os sons entram na palavra exata (wordT).
import palavras from '../public/palavras.json';

export const FPS = 30;
export type Palavra = {w: string; s: number; e: number};
export const PAL = palavras as Palavra[];

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const easeOut = (x: number) => 1 - Math.pow(1 - x, 3.2);
export const easeInOut = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
export const prog = (t: number, a: number, b: number, e: (x: number) => number = easeOut) => e(clamp01((t - a) / (b - a)));
/** entra com um leve "passa e volta" (escala 0 → 1,08 → 1): o pop do estilo */
export const pop = (t: number, a: number, d = 0.32) => {
  const x = clamp01((t - a) / d);
  if (x <= 0) return 0;
  const c1 = 1.9, c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
};
/** some (1 → 0) em d segundos a partir de a */
export const sai = (t: number, a: number, d = 0.2) => 1 - prog(t, a, a + d);

const norm = (w: string) => w.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]/g, '');
/** a palavra `txt` (n-ésima ocorrência depois de `depoisDe` s). Lança erro se não achar: nunca chute tempo. */
export const wordT = (txt: string, nth = 1, depoisDe = -1): Palavra => {
  let n = 0;
  for (const p of PAL) if (p.s > depoisDe + 1e-6 && norm(p.w) === norm(txt) && ++n === nth) return p;
  throw new Error(`palavra não achada: "${txt}" (${nth}ª) depois de ${depoisDe}s`);
};
/** início de uma sequência de palavras ("hora doze"), para não confundir com palavras soltas repetidas */
export const fraseT = (txt: string, depoisDe = -1): Palavra => {
  const alvo = txt.split(/\s+/).map(norm);
  for (let i = 0; i < PAL.length; i++) {
    if (PAL[i].s <= depoisDe + 1e-6) continue;
    if (alvo.every((a, k) => PAL[i + k] && norm(PAL[i + k].w) === a)) return {w: txt, s: PAL[i].s, e: PAL[i + alvo.length - 1].e};
  }
  throw new Error(`frase não achada: "${txt}" depois de ${depoisDe}s`);
};
