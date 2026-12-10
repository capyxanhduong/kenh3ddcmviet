import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {FONTS} from '../styles/theme';
import type {Frame} from '../types';

export type SourceCitationProps = {
  text: string;
  startFrame: Frame;
  endFrame: Frame;
};

export const SourceCitation: React.FC<SourceCitationProps> = ({text, startFrame, endFrame}) => {
  const frame = useCurrentFrame();
  if (!text || frame < startFrame || frame >= endFrame) return null;
  const fadeIn = interpolate(frame - startFrame, [0, 6], [0, 0.75], {extrapolateRight: 'clamp'});

  return (
    <div
      style={{
        position: 'absolute',
        bottom: 48,
        left: 48,
        fontFamily: FONTS.sans,
        fontSize: 13,
        color: '#FFFFFF',
        textShadow: '0 1px 3px rgba(0,0,0,0.9)',
        opacity: fadeIn,
        pointerEvents: 'none',
      }}
    >
      {text}
    </div>
  );
};
