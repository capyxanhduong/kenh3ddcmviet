import React from 'react';
import { Composition } from 'remotion';
import { SmokeTest10s } from './compositions/SmokeTest10s';
import { FPS } from './styles/theme';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="SmokeTest10s"
        component={SmokeTest10s}
        durationInFrames={300}
        fps={FPS}
        width={1920}
        height={1080}
      />
    </>
  );
};
