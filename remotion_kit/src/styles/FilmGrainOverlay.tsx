import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';

export interface FilmGrainOverlayProps {
  opacity?: number;
  vignetteStrength?: number;
}

export const FilmGrainOverlay: React.FC<FilmGrainOverlayProps> = ({
  opacity = 0.05,
  vignetteStrength = 0.48,
}) => {
  const frame = useCurrentFrame();
  const seed = (frame % 24) + 1;

  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <svg width="100%" height="100%" style={{ opacity, mixBlendMode: 'overlay' }}>
        <filter id={`fern-grain-${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed={seed} />
        </filter>
        <rect width="100%" height="100%" filter={`url(#fern-grain-${seed})`} />
      </svg>
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at center, rgba(0,0,0,0) 55%, rgba(0,0,0,${vignetteStrength}) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};
