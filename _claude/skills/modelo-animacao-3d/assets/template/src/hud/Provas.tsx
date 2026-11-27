// Peças de HUD do vídeo da gestante: a "prova" (folha de lei) em moldura/celular/TV, o teste de gravidez, a linha do tempo e o selo da Laquila.
import React from 'react';
import {C, FONTE} from '../tema';
import {pop, prog} from '../tempo';
import {Cartao, Etiqueta} from './Hud';

const BORDA = `6px solid ${C.tinta}`;
const SOMBRA = '0 10px 0 rgba(0,0,0,0.22)';

/** folha de lei/súmula: entra deslizando dentro do aparelho e o trecho `destaque` é grifado em amarelo, linha a linha, de grifoA a grifoB. */
export const Documento: React.FC<{
  t: number; em: number; tipo: 'moldura' | 'celular' | 'tv';
  orgao: string; titulo: string; antes?: string; destaque: string; depois?: string;
  grifoA: number; grifoB: number; carimbo?: string; carimboEm?: number;
}> = ({t, em, tipo, orgao, titulo, antes = '', destaque, depois = '', grifoA, grifoB, carimbo, carimboEm}) => {
  const entra = prog(t, em + 0.1, em + 0.6);
  const g = prog(t, grifoA, grifoB, (x) => x);
  const papelLarg = tipo === 'tv' ? 760 : tipo === 'celular' ? 452 : 600;
  const fonte = tipo === 'celular' ? 32 : 35;
  const folha = (
    <div style={{width: papelLarg, background: '#FFFDF6', padding: tipo === 'celular' ? '24px 24px 30px' : '28px 34px 34px', boxSizing: 'border-box', fontFamily: 'Georgia, serif', color: '#1A1A1A',
      transform: `translateY(${(1 - entra) * 140}px)`, opacity: entra, position: 'relative', boxShadow: '0 6px 0 rgba(0,0,0,0.15)'}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 14, borderBottom: '3px solid #1A1A1A', paddingBottom: 10, marginBottom: 14}}>
        <div style={{width: 44, height: 44, borderRadius: 99, border: '4px solid #1A1A1A', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Georgia, serif', fontWeight: 700, fontSize: 26}}>§</div>
        <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 28, letterSpacing: '0.05em', lineHeight: 1.05}}>{orgao.toUpperCase()}</div>
      </div>
      <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: tipo === 'celular' ? 44 : 50, lineHeight: 1, marginBottom: 12}}>{titulo}</div>
      <div style={{fontSize: fonte, lineHeight: 1.3}}>
        {antes}
        <span style={{backgroundImage: `linear-gradient(${C.amarelo}, ${C.amarelo})`, backgroundRepeat: 'no-repeat', backgroundSize: `${g * 100}% 100%`, fontWeight: g > 0 ? 700 : 400}}>{destaque}</span>
        {depois}
      </div>
      {carimbo && carimboEm !== undefined && t >= carimboEm && (
        <div style={{position: 'absolute', right: 20, bottom: 16, transform: `rotate(-12deg) scale(${pop(t, carimboEm, 0.25)})`, border: `6px solid ${C.verde}`, color: C.verde,
          borderRadius: 14, padding: '2px 16px', fontFamily: FONTE, fontWeight: 900, fontSize: 40, letterSpacing: '0.04em', background: 'rgba(255,255,255,0.9)'}}>{carimbo}</div>
      )}
    </div>
  );

  if (tipo === 'tv') return (
    <div style={{position: 'relative', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      <div style={{width: 940, height: 600, background: '#1B1D22', border: BORDA, borderRadius: 34, boxShadow: SOMBRA, padding: 24, boxSizing: 'border-box'}}>
        <div style={{width: '100%', height: '100%', borderRadius: 14, overflow: 'hidden', background: 'linear-gradient(180deg, #2B4C7E, #1A2C4E)', display: 'flex', justifyContent: 'center', paddingTop: 30, boxSizing: 'border-box', position: 'relative'}}>
          {folha}
          <div style={{position: 'absolute', left: 16, top: 14, background: C.vermelho, color: '#fff', fontFamily: FONTE, fontWeight: 900, fontSize: 26, padding: '2px 12px', borderRadius: 8}}>● LEI</div>
        </div>
      </div>
      <div style={{width: 60, height: 40, background: '#1B1D22', borderLeft: BORDA, borderRight: BORDA}} />
      <div style={{width: 320, height: 26, background: '#1B1D22', border: BORDA, borderRadius: 99}} />
    </div>
  );

  if (tipo === 'celular') return (
    <div style={{width: 540, height: 860, background: '#1B1D22', border: BORDA, borderRadius: 70, boxShadow: SOMBRA, padding: '62px 22px 40px', boxSizing: 'border-box', position: 'relative'}}>
      <div style={{position: 'absolute', left: '50%', top: 22, width: 130, height: 26, borderRadius: 99, background: '#000', transform: 'translateX(-50%)'}} />
      <div style={{width: '100%', height: '100%', borderRadius: 34, overflow: 'hidden', background: '#E9EEF5'}}>
        <div style={{background: C.papel, borderBottom: '3px solid #CCD3DD', padding: '12px 20px', fontFamily: FONTE, fontWeight: 800, fontSize: 28, color: '#555'}}>lei · gestante</div>
        <div style={{padding: '18px 22px'}}>{folha}</div>
      </div>
    </div>
  );

  // moldura de quadro pendurado na parede (balança na entrada)
  const balanco = Math.sin((t - em) * 9) * 4 * Math.max(0, 1 - (t - em) / 1.4);
  return (
    <div style={{position: 'relative', transform: `rotate(${balanco}deg)`, transformOrigin: '50% -60px'}}>
      <svg width="300" height="80" style={{position: 'absolute', left: '50%', top: -74, transform: 'translateX(-50%)'}}>
        <path d="M30 78 L150 12 L270 78" stroke={C.tinta} strokeWidth="6" fill="none" /><circle cx="150" cy="12" r="10" fill={C.tinta} />
      </svg>
      <div style={{border: BORDA, borderRadius: 14, boxShadow: SOMBRA, background: '#8A5A33', padding: 26}}>
        <div style={{border: '6px solid #5E3A1E', background: '#E8DDC6', padding: 18}}>{folha}</div>
      </div>
    </div>
  );
};

/** teste de gravidez com as duas listrinhas (a segunda aparece em positivoEm) */
export const TesteGravidez: React.FC<{t: number; positivoEm: number}> = ({t, positivoEm}) => {
  const k = prog(t, positivoEm, positivoEm + 0.5);
  return (
    <div style={{position: 'relative', transform: 'rotate(-12deg)'}}>
      <div style={{width: 660, height: 170, background: C.papel, border: BORDA, borderRadius: 85, boxShadow: SOMBRA, display: 'flex', alignItems: 'center', paddingLeft: 50, boxSizing: 'border-box', gap: 40, overflow: 'hidden'}}>
        <div style={{width: 130, height: 76, borderRadius: 18, border: `5px solid ${C.tinta}`, background: '#F3F5F8', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 24, flex: 'none'}}>
          <div style={{width: 13, height: 50, background: '#D2386C', borderRadius: 4}} />
          <div style={{width: 13, height: 50, background: '#D2386C', borderRadius: 4, opacity: k, transform: `scaleY(${k})`}} />
        </div>
        <div style={{width: 62, height: 62, borderRadius: 99, border: `5px solid ${C.tinta}`, background: '#F3F5F8', flex: 'none'}} />
        <div style={{flex: 1, alignSelf: 'stretch', background: '#7FB6E8', borderLeft: BORDA}} />
      </div>
      {t >= positivoEm + 0.25 && <div style={{position: 'absolute', left: 60, top: -90, transform: `scale(${pop(t, positivoEm + 0.25)})`}}><Etiqueta texto="Positivo" cor={C.verde} /></div>}
    </div>
  );
};

type Marco = {x: number; rotulo: string; em: number; cor?: string; riscado?: number; cima?: boolean};
/** linha do tempo: marcos entram em tempos diferentes e uma faixa verde (protegida) se estende */
export const LinhaTempo: React.FC<{t: number; larg?: number; titulo?: string; marcos: Marco[]; faixa?: {de: number; ate: number; em: number; rotulo?: string}; fonte?: string}> = ({t, larg = 920, titulo, marcos, faixa, fonte}) => {
  const W = larg - 300;
  const kf = faixa ? prog(t, faixa.em, faixa.em + 0.7) : 0;
  return (
    <Cartao larg={larg} faixa={titulo} corFaixa={C.amarelo} pad={30}>
      <div style={{position: 'relative', height: 260, margin: '0 120px'}}>
        <div style={{position: 'absolute', left: -60, right: -60, top: 124, height: 12, background: C.tinta, borderRadius: 99}} />
        {faixa && kf > 0 && (
          <div style={{position: 'absolute', left: faixa.de * W, top: 112, width: (faixa.ate - faixa.de) * W * kf, height: 36, background: C.verde, border: `5px solid ${C.tinta}`, borderRadius: 99, boxSizing: 'border-box'}} />
        )}
        {faixa?.rotulo && kf > 0.95 && (
          <div style={{position: 'absolute', left: ((faixa.de + faixa.ate) / 2) * W, top: 168, transform: `translateX(-50%) scale(${pop(t, faixa.em + 0.7)})`, fontFamily: FONTE, fontWeight: 900, fontSize: 36, color: C.verde, whiteSpace: 'nowrap'}}>{faixa.rotulo}</div>
        )}
        {marcos.map((m, i) => {
          if (t < m.em) return null;
          const s = pop(t, m.em), r = m.riscado !== undefined ? prog(t, m.riscado, m.riscado + 0.3) : 0;
          const cima = m.cima ?? true;
          return (
            <div key={i} style={{position: 'absolute', left: m.x * W, top: 130, width: 0, height: 0}}>
              <div style={{position: 'absolute', left: -22, top: -22, width: 44, height: 44, borderRadius: 99, background: m.cor ?? C.azul, border: `6px solid ${C.tinta}`, boxSizing: 'border-box', transform: `scale(${s})`}} />
              <div style={{position: 'absolute', left: 0, top: cima ? -88 : 40, transform: `translateX(-50%) scale(${s})`, fontFamily: FONTE, fontWeight: 900, fontSize: 34, whiteSpace: 'nowrap', textAlign: 'center',
                color: r > 0 ? C.cinza : C.tinta, lineHeight: 1}}>
                {m.rotulo.toUpperCase()}
                {r > 0 && <div style={{position: 'absolute', left: -8, right: -8, top: '45%', height: 7, background: C.vermelho, transform: `scaleX(${r})`, transformOrigin: 'left'}} />}
              </div>
            </div>
          );
        })}
      </div>
      {fonte && <div style={{fontWeight: 700, fontSize: 28, color: '#666', textAlign: 'right'}}>{fonte}</div>}
    </Cartao>
  );
};

/** selo da página: monograma "L" dourado no círculo escuro + @ (sem foto) */
export const SeloLaquila: React.FC<{perfil: string}> = ({perfil}) => (
  <div style={{position: 'absolute', right: 56, top: 150, display: 'flex', alignItems: 'center', gap: 12, background: C.papel, border: `4px solid ${C.tinta}`,
    borderRadius: 99, padding: '6px 22px 6px 6px', boxShadow: '0 6px 0 rgba(0,0,0,0.18)', fontFamily: FONTE, fontWeight: 800, fontSize: 28, color: C.tinta}}>
    <div style={{width: 52, height: 52, borderRadius: 99, background: 'radial-gradient(circle at 35% 30%, #3A3A3A, #111)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{width: 30, height: 32, border: '2px solid #C9A24A', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Georgia, serif', fontWeight: 700, fontSize: 24, color: '#D9B65A', lineHeight: 1}}>L</div>
    </div>
    {perfil}
  </div>
);
