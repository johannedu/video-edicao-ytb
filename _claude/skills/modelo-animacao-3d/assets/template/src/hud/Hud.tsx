// A camada 2D por cima do 3D: tudo branco com contorno preto grosso, cantos redondos, sombra dura e entrada com pop.
// Tamanhos pensados para 1080×1920 (lido no celular): nada abaixo de 30 px.
import React from 'react';
import {Img, staticFile} from 'remotion';
import {C, FONTE} from '../tema';
import {pop, prog, sai} from '../tempo';

const BORDA = `6px solid ${C.tinta}`;
const SOMBRA = '0 10px 0 rgba(0,0,0,0.22)';
const base: React.CSSProperties = {position: 'absolute', fontFamily: FONTE, color: C.tinta, boxSizing: 'border-box'};

/** envelope de entrada/saída: escala com pop na entrada, encolhe na saída */
export const Pop: React.FC<{t: number; em: number; ate?: number; x: number; y: number; origem?: string; rot?: number; children: React.ReactNode}> = ({t, em, ate, x, y, origem = 'center', rot = 0, children}) => {
  if (t < em || (ate !== undefined && t > ate + 0.2)) return null;
  const s = pop(t, em) * (ate !== undefined ? sai(t, ate) : 1);
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) scale(${s}) rotate(${rot}deg)`, transformOrigin: origem}}>
      {children}
    </div>
  );
};

/** etiqueta pequena com bolinha colorida: "• SEM LUZ", "• FECHADA", "• A LUZ VOLTOU" */
export const Etiqueta: React.FC<{texto: string; cor?: string}> = ({texto, cor = C.vermelho}) => (
  <div style={{...base, position: 'relative', display: 'flex', alignItems: 'center', gap: 14, background: C.papel, border: `5px solid ${C.tinta}`,
    borderRadius: 999, padding: '10px 26px 10px 20px', fontWeight: 800, fontSize: 36, letterSpacing: '0.02em', whiteSpace: 'nowrap', boxShadow: '0 6px 0 rgba(0,0,0,0.2)'}}>
    <span style={{width: 20, height: 20, borderRadius: 99, background: cor}} />{texto.toUpperCase()}
  </div>
);

/** palavra-chave grande amarela com contorno: "COMIDA", "PERFIL DA EMPRESA" */
export const Titulo: React.FC<{texto: string; cor?: string; tam?: number}> = ({texto, cor = C.amarelo, tam = 96}) => (
  <div style={{...base, position: 'relative', fontWeight: 900, fontSize: tam, lineHeight: 0.98, color: cor, textAlign: 'center', whiteSpace: 'pre',
    WebkitTextStroke: `${Math.round(tam * 0.16)}px ${C.tinta}`, paintOrder: 'stroke fill', textShadow: '0 9px 0 rgba(0,0,0,0.3)', letterSpacing: '-0.01em'}}>
    {texto.toUpperCase()}
  </div>
);

/** cartão branco de contorno preto (com faixa de título colorida opcional) */
export const Cartao: React.FC<{larg?: number; faixa?: string; corFaixa?: string; children?: React.ReactNode; pad?: number}> = ({larg = 620, faixa, corFaixa = C.laranja, children, pad = 30}) => (
  <div style={{...base, position: 'relative', width: larg, background: C.papel, border: BORDA, borderRadius: 34, boxShadow: SOMBRA, overflow: 'hidden'}}>
    {faixa && <div style={{background: corFaixa, borderBottom: BORDA, padding: '14px 28px', fontWeight: 900, fontSize: 44, letterSpacing: '0.02em', color: C.tinta}}>{faixa.toUpperCase()}</div>}
    <div style={{padding: pad}}>{children}</div>
  </div>
);

/** balão de fala/pensamento acima de um boneco: "1h?", "???", "CUIDA DO MEU CASO?" */
export const Balao: React.FC<{texto: string; tam?: number; corDestaque?: string; destaque?: string}> = ({texto, tam = 64, corDestaque = C.azul, destaque}) => (
  <div style={{...base, position: 'relative', background: C.papel, border: BORDA, borderRadius: 60, padding: '22px 40px', fontWeight: 900, fontSize: tam,
    textAlign: 'center', lineHeight: 1.02, boxShadow: SOMBRA, whiteSpace: 'pre'}}>
    {texto.toUpperCase()}
    {destaque && <div style={{color: corDestaque}}>{destaque.toUpperCase()}</div>}
    <div style={{position: 'absolute', left: '50%', bottom: -30, width: 44, height: 44, background: C.papel, borderRight: BORDA, borderBottom: BORDA, transform: 'translateX(-50%) rotate(45deg)'}} />
  </div>
);

/** selinho "exemplo ilustrativo" (sempre que o número/tela é inventado para ilustrar) */
export const Ilustrativo: React.FC = () => (
  <div style={{...base, position: 'relative', background: 'rgba(255,255,255,0.9)', borderRadius: 99, padding: '6px 18px', fontWeight: 700, fontSize: 24, color: '#555', whiteSpace: 'nowrap'}}>exemplo ilustrativo</div>
);

/** placar de tempo no topo: "HORA 08" com o subtítulo "DIA 1 · 14h". Vira (flip) quando o número muda. */
export const Contador: React.FC<{t: number; rotulo?: string; marcos: {t: number; valor: string; sub?: string}[]; y?: number}> = ({t, rotulo = 'HORA', marcos, y = 200}) => {
  let i = -1; marcos.forEach((m, k) => { if (m.t <= t) i = k; });
  if (i < 0) return null;
  const m = marcos[i], flip = prog(t, m.t, m.t + 0.28);
  return (
    <div style={{position: 'absolute', left: 540, top: y, transform: 'translateX(-50%)', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      <div style={{...base, position: 'relative', width: 270, background: C.papel, border: BORDA, borderRadius: 26, overflow: 'hidden', boxShadow: SOMBRA, textAlign: 'center'}}>
        <div style={{background: C.tinta, color: C.papel, fontWeight: 800, fontSize: 30, letterSpacing: '0.12em', padding: '6px 0'}}>{rotulo}</div>
        <div style={{fontWeight: 900, fontSize: 132, lineHeight: 1.05, transform: `scaleY(${0.35 + 0.65 * flip})`, opacity: 0.3 + 0.7 * flip}}>{m.valor}</div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 128, height: 3, background: 'rgba(0,0,0,0.12)'}} />
      </div>
      {m.sub && <div style={{...base, position: 'relative', marginTop: 12, background: C.papel, border: `4px solid ${C.tinta}`, borderRadius: 99, padding: '4px 22px', fontWeight: 800, fontSize: 28, whiteSpace: 'nowrap'}}>{m.sub}</div>}
    </div>
  );
};

/** progresso tipo "3/7" (itens do kit, passos feitos). Dá um pulo quando sobe; fica verde no fim. */
export const Progresso: React.FC<{t: number; total: number; marcos: number[]; x?: number; y?: number; icone?: string}> = ({t, total, marcos, x = 880, y = 1370, icone = '🎒'}) => {
  const n = marcos.filter((m) => m <= t).length, ult = marcos[n - 1] ?? -9;
  const pulo = 1 + 0.25 * Math.max(0, 1 - Math.abs(t - ult - 0.12) / 0.12);
  const fim = n >= total;
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) scale(${pulo})`}}>
      <div style={{...base, position: 'relative', display: 'flex', alignItems: 'center', gap: 10, background: fim ? C.verde : C.papel, color: fim ? C.papel : C.tinta,
        border: BORDA, borderRadius: 99, padding: '8px 26px', fontWeight: 900, fontSize: 58, boxShadow: SOMBRA}}>
        <span style={{fontSize: 44}}>{icone}</span>{n}/{total}
      </div>
    </div>
  );
};

/** selo do criador no alto à direita: foto redonda + @perfil (foto em public/avatar.png; sem foto, só o @) */
export const Selo: React.FC<{perfil: string; foto?: boolean}> = ({perfil, foto = true}) => (
  <div style={{position: 'absolute', right: 56, top: 150, display: 'flex', alignItems: 'center', gap: 12, background: C.papel, border: `4px solid ${C.tinta}`,
    borderRadius: 99, padding: foto ? '6px 22px 6px 6px' : '8px 22px', boxShadow: '0 6px 0 rgba(0,0,0,0.18)', fontFamily: FONTE, fontWeight: 800, fontSize: 28, color: C.tinta}}>
    {foto && <Img src={staticFile('avatar.png')} style={{width: 52, height: 52, borderRadius: 99, objectFit: 'cover'}} />}
    {perfil}
  </div>
);

/** lista final (o resumo de tudo que o vídeo nomeou), itens entrando um a um */
export const Checklist: React.FC<{t: number; titulo: string; itens: {texto: string; em: number; destaque?: boolean}[]; larg?: number}> = ({t, titulo, itens, larg = 700}) => (
  <Cartao larg={larg} faixa={titulo} corFaixa={C.vermelho} pad={26}>
    {itens.map((it, i) => {
      const k = prog(t, it.em, it.em + 0.25);
      return (
        <div key={i} style={{display: 'flex', alignItems: 'center', gap: 18, fontWeight: 800, fontSize: 44, padding: '6px 0', opacity: k, transform: `translateX(${(1 - k) * -30}px)`,
          color: it.destaque ? C.vermelho : C.tinta}}>
          <span style={{width: 36, height: 36, border: `5px solid ${C.tinta}`, borderRadius: 8}} />{it.texto}
        </div>
      );
    })}
  </Cartao>
);

/** chuva (sobre o 3D) */
export const Chuva: React.FC<{t: number}> = ({t}) => (
  <div style={{position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none'}}>
    {Array.from({length: 120}, (_, i) => {
      const x = (i * 97.3) % 1180 - 50, v = 1500 + (i % 7) * 140, y = ((t * v + i * 331) % 2200) - 200;
      return <div key={i} style={{position: 'absolute', left: x + y * 0.12, top: y, width: 3, height: 70, background: 'rgba(255,255,255,0.45)', transform: 'rotate(7deg)'}} />;
    })}
  </div>
);

/** barra de busca genérica que digita o texto entre a e b (sem logo de buscador real) */
export const Busca: React.FC<{t: number; texto: string; a: number; b: number; larg?: number}> = ({t, texto, a, b, larg = 820}) => {
  const n = Math.round(texto.length * Math.min(1, Math.max(0, (t - a) / (b - a))));
  const cursor = Math.floor(t * 3) % 2 === 0;
  return (
    <div style={{...base, position: 'relative', width: larg, display: 'flex', alignItems: 'center', gap: 22, background: C.papel, border: BORDA, borderRadius: 999,
      padding: '22px 36px', boxShadow: SOMBRA, fontWeight: 800, fontSize: 52, whiteSpace: 'nowrap', overflow: 'hidden'}}>
      <svg width="52" height="52" viewBox="0 0 24 24"><circle cx="10" cy="10" r="6.5" fill="none" stroke={C.tinta} strokeWidth="3" /><path d="M15 15l6 6" stroke={C.tinta} strokeWidth="3.4" strokeLinecap="round" /></svg>
      <span>{texto.slice(0, n)}<span style={{opacity: cursor ? 1 : 0, color: C.azul}}>|</span></span>
    </div>
  );
};

/** "leilão" de anúncios: n barras de lance; `ativos` diz quantas continuam (as outras somem); seta do preço do clique */
export const Leilao: React.FC<{t: number; total?: number; ativos: number; corte: number; precoEm?: number; larg?: number; titulo?: string}> = ({t, total = 6, ativos, corte, precoEm, larg = 640, titulo = 'Leilão do anúncio'}) => {
  const k = prog(t, corte, corte + 0.6);
  const alturas = [0.95, 0.82, 0.74, 0.6, 0.5, 0.42];
  return (
    <Cartao larg={larg} faixa={titulo} corFaixa={C.amarelo} pad={26}>
      <div style={{display: 'flex', alignItems: 'flex-end', gap: 18, height: 230}}>
        {Array.from({length: total}, (_, i) => {
          const sai_ = i >= ativos ? k : 0;
          return <div key={i} style={{flex: 1, height: `${alturas[i % 6] * 100 * (1 - sai_ * 0.85)}%`, background: i === 0 ? C.azul : C.cinza, opacity: 1 - sai_ * 0.75,
            border: `5px solid ${C.tinta}`, borderRadius: 12}} />;
        })}
      </div>
      <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 16, fontWeight: 800, fontSize: 36}}>
        <span>{Math.round(total - (total - ativos) * k)} disputando</span>
        {precoEm !== undefined && t >= precoEm && (
          <span style={{color: C.verde, transform: `scale(${pop(t, precoEm)})`, display: 'inline-block'}}>clique ▼</span>
        )}
      </div>
    </Cartao>
  );
};

/** agenda do mês: grade de dias que vão sendo marcados (marcados[i] = segundo em que o dia i ganha consulta) */
export const Agenda: React.FC<{t: number; mes: string; marcados: number[]; larg?: number}> = ({t, mes, marcados, larg = 700}) => (
  <Cartao larg={larg} faixa={mes} corFaixa={C.azul} pad={22}>
    <div style={{display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: 10}}>
      {Array.from({length: 28}, (_, i) => {
        const em = marcados[i], s = em !== undefined ? pop(t, em, 0.25) : 0;
        return (
          <div key={i} style={{height: 64, border: `4px solid ${C.tinta}`, borderRadius: 10, position: 'relative', fontWeight: 800, fontSize: 24, padding: '2px 6px', color: '#666'}}>
            {i + 1}
            {s > 0 && <div style={{position: 'absolute', inset: 6, top: 26, background: C.verde, borderRadius: 6, transform: `scale(${s})`}} />}
          </div>
        );
      })}
    </div>
  </Cartao>
);
