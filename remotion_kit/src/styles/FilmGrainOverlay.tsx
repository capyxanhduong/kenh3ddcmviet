import React from 'react';
import {AbsoluteFill, random, useCurrentFrame} from 'remotion';

export type FilmGrainOverlayProps = {
  opacity: number; // 0.04–0.06
  seed: string;
};

export const FilmGrainOverlay: React.FC<FilmGrainOverlayProps> = ({opacity, seed}) => {
  const frame = useCurrentFrame();
  const noiseSeed = Math.floor(random(`${seed}-${frame}`) * 1000);
  const id = `fern-grain-${noiseSeed}`;

  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <svg width="100%" height="100%" style={{opacity, mixBlendMode: 'overlay'}}>
        <filter id={id}>
          <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed={noiseSeed} />
        </filter>
        <rect width="100%" height="100%" filter={`url(#${id})`} />
      </svg>
      <AbsoluteFill
        style={{background: 'radial-gradient(circle at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.48) 100%)'}}
      />
    </AbsoluteFill>
  );
};
