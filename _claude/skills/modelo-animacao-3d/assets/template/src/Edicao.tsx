// Monta o vídeo: a cena da vez (3D + câmera), o HUD fixo, o HUD da cena, a legenda, a narração e os sons.
// Você quase nunca mexe aqui: o vídeo é escrito em src/plano.tsx.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, Sequence, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {Palco, fundoCeu, planoEm} from './kit/Palco';
import {Chuva} from './hud/Hud';
import {Legenda} from './hud/Legenda';
import {FONTE} from './tema';
import {FPS} from './tempo';
import {CENAS, DESTAQUES, DURACAO_S, HUD_FIXO, LEGENDA_OCULTA, NARRACAO, SONS} from './plano';

const fontes = Promise.all(
  [['CreatoDisplay-Bold.otf', '700'], ['CreatoDisplay-ExtraBold.otf', '800'], ['CreatoDisplay-Black.otf', '900']].map(([arq, peso]) =>
    loadFont({family: FONTE, url: staticFile(`fonts/${arq}`), weight: peso})),
);

export const Edicao: React.FC = () => {
  const [h] = useState(() => delayRender('fontes'));
  const [pronto, setPronto] = useState(false);
  useEffect(() => { fontes.then(() => { setPronto(true); continueRender(h); }); }, [h]);
  const t = useCurrentFrame() / FPS;

  let i = 0;
  CENAS.forEach((c, k) => { if (c.em <= t) i = k; });
  const cena = CENAS[i], ini = cena.em, fim = CENAS[i + 1]?.em ?? DURACAO_S;
  const ceu = cena.ceu ?? 'dia';
  const plano = planoEm(cena.camera, t, ini, fim);
  const oculta = LEGENDA_OCULTA.some(([a, b]) => t >= a && t < b);

  return (
    <AbsoluteFill style={{background: fundoCeu(ceu), overflow: 'hidden'}}>
      {pronto && (<>
        <Palco ceu={ceu} plano={plano} t={t}>{cena.mundo(t)}</Palco>
        {ceu === 'chuva' && <Chuva t={t} />}
        {cena.hud?.(t)}
        {HUD_FIXO(t)}
        <Legenda t={t} y={cena.legendaY ?? 1220} destaques={DESTAQUES} oculta={oculta} />
      </>)}
      {NARRACAO && <Audio src={staticFile(NARRACAO)} />}
      {SONS.map((s, k) => (
        <Sequence key={k} from={Math.max(0, Math.round(s.t * FPS))} durationInFrames={Math.round((s.dur ?? 2) * FPS)}>
          <Audio src={staticFile(`sfx/${s.arq}`)} volume={s.vol ?? 0.5} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
