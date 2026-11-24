// O VÍDEO É ESCRITO AQUI. Este é o exemplo de demonstração (estrutura Relógio, 22 s):
// "Um cliente te manda mensagem às nove da noite. Hora zero... Hora um... Por isso... Hora doze... Salva esse vídeo..."
// Para um vídeo novo: troque public/narracao.wav e public/palavras.json e reescreva T, CENAS, HUD_FIXO, SONS e DESTAQUES.
import React from 'react';
import {Arvore, Arbusto, Casa, Chao, Cidade, Estante, Fachada, Mesa, Nuvem, Poste, Rua, Sala} from './kit/Cenario';
import {Boneco} from './kit/Boneco';
import {Movimento} from './kit/Palco';
import {Balao, Cartao, Contador, Etiqueta, Ilustrativo, Pop, Titulo} from './hud/Hud';
import {C, Ceu} from './tema';
import {PAL, fraseT, wordT} from './tempo';

export type Cena = {
  em: number;                         // começa neste segundo (vai até a próxima cena)
  ceu?: Ceu;                          // dia · tarde · noite · chuva · interior
  camera: Movimento;                  // de → para, ease-in-out na cena toda (ou entre a/b)
  mundo: (t: number) => React.ReactNode;   // peças 3D
  hud?: (t: number) => React.ReactNode;    // textos/cartões desta cena
  legendaY?: number;                  // altura da legenda (centro), no espaço vazio da cena
};
export type Som = {t: number; arq: string; vol?: number; dur?: number};

// ---------- tempos (sempre da fala; nunca chute) ----------
const T = {
  cliente: wordT('cliente').s, nove: wordT('nove').s,
  h0: fraseT('hora zero').s, pergunta: wordT('pergunta').s,
  h1: fraseT('hora um').s, ninguem: wordT('ninguém').s,
  ele2: wordT('Ele', 1, 8).s, dois: wordT('dois').s,
  porIsso: fraseT('por isso').s, resposta: wordT('resposta').s, retorna: wordT('retorna.').s,
  h12: wordT('Hora', 3).s, outro: wordT('outro').s, primeiro: wordT('primeiro.').s,
  salva: wordT('Salva').s, quanto: wordT('quanto').s,
};
export const NARRACAO: string | null = 'narracao.wav';
export const DURACAO_S = PAL[PAL.length - 1].e + 1.2;
export const DESTAQUES = ['zero', '12', 'ninguém', 'automática', 'primeiro'];  // cuidado com palavras comuns ("um" pinta todos os "um")
export const LEGENDA_OCULTA: [number, number][] = [];

// ---------- personagens reaproveitados ----------
const cliente = {camisa: '#F28C28', pele: '#C68B5E', cabelo: '#2A1B12', semente: 2} as const;
const rival = {roupa: 'terno' as const, pele: '#E8B48C', cabelo: '#5A3A22', penteado: 'coque' as const, semente: 5};

// ---------- cenas ----------
const sala = (noite: boolean) => (t: number, pose: 'celular' | 'acena' | 'preocupado' = 'celular', desde = 0) => (<>
  <Chao cor={'#8CC36A'} />
  <Sala luz={noite} janelaNoite={noite} />
  <Boneco t={t} {...cliente} pos={[0.6, 0.1, 0.6]} rot={-15} segurando="celular" gestos={[{t: 0, pose: 'celular'}, {t: desde, pose}]} />
</>);
const ruaNoite = (t: number) => (<>
  <Chao /><Rua pos={[0, 0, 5]} comp={80} />
  <Cidade raio={55} />
  <Fachada pos={[-9, 0, -1]} texto="Advocacia" fechada />
  <Fachada pos={[0, 0, -1]} texto="Advogados" cor={'#3A4F7A'} corPlaca={'#3A4F7A'} fechada />
  <Fachada pos={[9, 0, -1]} texto="Jurídico" cor={'#7A3A3A'} corPlaca={'#7A3A3A'} fechada />
  {[-13.5, -4.5, 4.5, 13.5].map((x) => <Poste key={x} pos={[x, 0, 2.4]} />)}
</>);

export const CENAS: Cena[] = [
  { // gancho: mensagem às 21h
    em: 0, ceu: 'noite', legendaY: 1240,
    camera: {de: {alvo: [0.4, 1.1, 0.4], dist: 11, yaw: -8, pitch: 16}, para: {alvo: [0.5, 1.2, 0.5], dist: 8.2, yaw: 6, pitch: 12}},
    mundo: (t) => sala(true)(t),
    hud: (t) => (<>
      <Pop t={t} em={0.05} x={540} y={420}><Titulo texto={'As primeiras\n12 horas'} tam={110} /></Pop>
      <Pop t={t} em={T.nove} x={540} y={1560}><Cartao larg={640} faixa="Nova mensagem" corFaixa={C.verde} pad={24}>
        <div style={{fontWeight: 800, fontSize: 40}}>Oi, vocês atendem meu caso?</div>
        <div style={{fontWeight: 700, fontSize: 30, color: C.cinza, marginTop: 8}}>21:00</div>
      </Cartao></Pop>
    </>),
  },
  { // hora zero: a pergunta
    em: T.h0, ceu: 'noite', legendaY: 1420,
    camera: {de: {alvo: [0.6, 1.5, 0.6], dist: 4.6, yaw: 20, pitch: 8}, para: {alvo: [0.6, 1.5, 0.6], dist: 3.9, yaw: 30, pitch: 6}},
    mundo: (t) => sala(true)(t, 'celular'),
    hud: (t) => <Pop t={t} em={T.pergunta} x={600} y={700}><Balao texto={'Atende o\nmeu caso?'} /></Pop>,
  },
  { // hora um: ninguém responde (escritório fechado)
    em: T.h1, ceu: 'noite', legendaY: 1250,
    camera: {de: {alvo: [-9, 2.4, 0], dist: 24, yaw: -8, pitch: 12}, para: {alvo: [-9, 2.2, 0], dist: 20, yaw: 4, pitch: 10}},
    mundo: ruaNoite,
    hud: (t) => <Pop t={t} em={T.ninguem} x={540} y={620}><Etiqueta texto="Sem resposta" /></Pop>,
  },
  { // manda para mais dois
    em: T.ele2, ceu: 'noite', legendaY: 1300,
    camera: {de: {alvo: [-5, 2.6, 0], dist: 36, yaw: -6, pitch: 14}, para: {alvo: [5, 2.6, 0], dist: 34, yaw: 6, pitch: 14}},
    mundo: ruaNoite,
    hud: (t) => (<>
      <Pop t={t} em={T.dois} x={560} y={700}><Etiqueta texto="Enviada" cor={C.azul} /></Pop>
      <Pop t={t} em={T.dois + 0.25} x={900} y={760}><Etiqueta texto="Enviada" cor={C.azul} /></Pop>
    </>),
  },
  { // por isso: resposta automática
    em: T.porIsso, ceu: 'noite', legendaY: 1450,
    camera: {de: {alvo: [0.6, 2.3, 0.6], dist: 8, yaw: -20, pitch: 14}, para: {alvo: [0.6, 2.2, 0.6], dist: 6.8, yaw: -8, pitch: 10}},
    mundo: (t) => sala(true)(t, 'acena', T.retorna),
    hud: (t) => (<>
      <Pop t={t} em={T.resposta} x={540} y={570}><Titulo texto={'Resposta\nautomática'} /></Pop>
      <Pop t={t} em={T.resposta + 0.35} x={540} y={800}><Cartao larg={700} faixa="Resposta automática" corFaixa={C.verde} pad={24}>
        <div style={{fontWeight: 800, fontSize: 38, lineHeight: 1.2}}>Olá! Recebemos sua mensagem. Retornamos amanhã às 9h.</div>
      </Cartao></Pop>
      <Pop t={t} em={T.resposta + 0.6} x={540} y={985}><Ilustrativo /></Pop>
    </>),
  },
  { // hora doze: o outro escritório respondeu primeiro
    em: T.h12, ceu: 'dia', legendaY: 1250,
    camera: {de: {alvo: [8.6, 2, 1], dist: 20, yaw: 14, pitch: 10}, para: {alvo: [8.8, 1.6, 1.6], dist: 14, yaw: -4, pitch: 8}},
    mundo: (t) => (<>
      <Chao /><Rua pos={[0, 0, 5]} comp={80} /><Cidade raio={55} />
      <Fachada pos={[0, 0, -1]} texto="Advogados" cor={'#3A4F7A'} corPlaca={'#3A4F7A'} />
      <Fachada pos={[9, 0, -1]} texto="Jurídico" cor={'#7A3A3A'} corPlaca={'#7A3A3A'} toldo={'#2E9E5B'} />
      <Arvore pos={[14, 0, 2.6]} semente={3} /><Arbusto pos={[4.5, 0, 2.4]} />
      <Nuvem pos={[2, 14, -20]} esc={1.6} />
      <Boneco t={t} {...rival} pos={[10.6, 0.14, 2.2]} rot={-25} gestos={[{t: 0, pose: 'parado'}, {t: T.outro, pose: 'acena'}]} />
      <Boneco t={t} {...cliente} anda={{de: [4, 3.2], para: [8.6, 2.6], a: T.h12, b: T.primeiro}} />
    </>),
    hud: (t) => <Pop t={t} em={T.primeiro} x={540} y={640}><Etiqueta texto="Respondeu primeiro" cor={C.laranja} /></Pop>,
  },
  { // CTA
    em: T.salva, ceu: 'interior', legendaY: 1400,
    camera: {de: {alvo: [0, 1.4, 0], dist: 7.5, yaw: 10, pitch: 10}, para: {alvo: [0, 1.5, 0], dist: 6, yaw: -6, pitch: 8}},
    mundo: (t) => (<>
      <Chao cor={'#C9A27A'} />
      <Sala parede={'#DDE6E0'} />
      <Estante pos={[-2.2, 0.1, -2.7]} /><Mesa pos={[1.2, 0.1, -0.8]} />
      <Boneco t={t} roupa="terno" pele="#8D5A3B" pos={[0, 0.1, 0.6]} semente={9} gestos={[{t: 0, pose: 'parado'}, {t: T.quanto, pose: 'pensa'}]} />
    </>),
    hud: (t) => <Pop t={t} em={T.quanto} x={540} y={600}><Balao texto="Quanto tempo" destaque="você leva?" tam={70} /></Pop>,
  },
];

// ---------- HUD fixo (fica por cima de todas as cenas) ----------
export const HUD_FIXO = (t: number) => (
  <Contador t={t} marcos={[
    {t: T.h0, valor: '00', sub: '21h'},
    {t: T.h1, valor: '01', sub: '22h'},
    {t: T.h12, valor: '12', sub: '9h da manhã'},
  ]} />
);

// ---------- sons (na palavra; volumes já baixos: a voz manda) ----------
export const SONS: Som[] = [
  {t: 0.05, arq: 'pop.wav', vol: 0.45},
  {t: T.nove, arq: 'notificacao.wav', vol: 0.5},
  {t: T.h0, arq: 'tique.wav', vol: 0.55}, {t: T.pergunta, arq: 'pop.wav', vol: 0.4},
  {t: T.h1, arq: 'tique.wav', vol: 0.55}, {t: T.ninguem, arq: 'baque.wav', vol: 0.45},
  {t: T.ele2, arq: 'whoosh.wav', vol: 0.35}, {t: T.dois, arq: 'notificacao.wav', vol: 0.35}, {t: T.dois + 0.25, arq: 'notificacao.wav', vol: 0.3},
  {t: T.resposta, arq: 'acerto.wav', vol: 0.5},
  {t: T.h12, arq: 'tique.wav', vol: 0.55}, {t: T.primeiro, arq: 'baque.wav', vol: 0.4},
  {t: T.salva, arq: 'whoosh.wav', vol: 0.35}, {t: T.quanto, arq: 'pop.wav', vol: 0.4},
];
