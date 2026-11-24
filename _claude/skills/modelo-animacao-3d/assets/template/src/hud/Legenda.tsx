// Legenda do estilo: blocos de 1 a 3 palavras, branca, pesada, contorno preto grosso, entra com pop na palavra.
// Fica no espaço vazio da cena (y por cena) e nunca em cima de um cartão.
import React from 'react';
import {C, FONTE} from '../tema';
import {PAL, Palavra, pop} from '../tempo';

type Bloco = {txt: string; s: number; fim: number; palavras: Palavra[]};
const PONT = /[.,!?:;]$/;
const MAX_CHARS = 16;

export const blocos = (pal: Palavra[] = PAL): Bloco[] => {
  const out: Bloco[] = [];
  let cur: Palavra[] = [];
  const fecha = () => { if (cur.length) out.push({txt: cur.map((p) => p.w).join(' '), s: cur[0].s, fim: cur[cur.length - 1].e, palavras: cur}); cur = []; };
  pal.forEach((p, i) => {
    const ant = cur[cur.length - 1];
    const comprimento = cur.map((c) => c.w).join(' ').length + p.w.length + 1;
    if (ant && (PONT.test(ant.w) || cur.length >= 3 || comprimento > MAX_CHARS || p.s - ant.e > 0.35)) fecha();
    cur.push(p);
    if (i === pal.length - 1) fecha();
  });
  // cada bloco fica até o próximo começar (ou 0,5 s depois da última palavra, se houver pausa longa)
  out.forEach((b, i) => { const prox = out[i + 1]; b.fim = prox ? Math.min(prox.s, b.fim + 0.5) : b.fim + 0.6; });
  return out;
};
const BLOCOS = blocos();
const norm = (w: string) => w.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]/g, '');

export const Legenda: React.FC<{t: number; y: number; destaques?: string[]; oculta?: boolean}> = ({t, y, destaques = [], oculta}) => {
  if (oculta) return null;
  const b = BLOCOS.find((x) => t >= x.s && t < x.fim);
  if (!b) return null;
  const s = 0.82 + 0.18 * pop(t, b.s, 0.18);
  const dest = new Set(destaques.map(norm));
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: y, transform: `translateY(-50%) scale(${s})`, textAlign: 'center',
      fontFamily: FONTE, fontWeight: 900, fontSize: 96, lineHeight: 1.0, letterSpacing: '-0.01em', color: C.papel,
      WebkitTextStroke: `16px ${C.tinta}`, paintOrder: 'stroke fill', textShadow: '0 8px 0 rgba(0,0,0,0.35)'}}>
      {b.palavras.map((p, i) => (
        <span key={i} style={{color: dest.has(norm(p.w)) ? C.amarelo : C.papel}}>{p.w}{i < b.palavras.length - 1 ? ' ' : ''}</span>
      ))}
    </div>
  );
};
