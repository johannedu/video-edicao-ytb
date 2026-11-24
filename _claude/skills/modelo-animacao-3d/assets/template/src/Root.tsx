import React from 'react';
import {Composition} from 'remotion';
import {Edicao} from './Edicao';
import {FPS} from './tempo';
import {DURACAO_S} from './plano';
export const Root: React.FC = () => (
  <Composition id="Edicao" component={Edicao} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(DURACAO_S * FPS)} />
);
