import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, FONTS} from '../styles/theme';
import type {ForeignQuote} from '../types';

export type ForeignQuoteBubbleProps = ForeignQuote;

export const ForeignQuoteBubble: React.FC<ForeignQuoteBubbleProps> = ({
  original,
  translation,
  language,
  speaker,
  year,
  style,
  startFrame,
  endFrame,
}) => {
  const frame = useCurrentFrame();
  if (frame < startFrame || frame >= endFrame) return null;
  const local = frame - startFrame;
  const typing = style === 'typewriter';
  // Gõ hết nguyên văn trong 70% thời lượng bubble.
  const progress = typing ? Math.min(1, local / Math.max(1, (endFrame - startFrame) * 0.7)) : 1;
  const opacity = interpolate(local, [0, 8], [0, 1], {extrapolateRight: 'clamp'});
  const header = [speaker, language.toUpperCase(), year].filter(Boolean).join(' • ');

  return (
    <div
      style={{
        position: 'absolute',
        bottom: 96,
        left: '50%',
        transform: 'translateX(-50%)',
        width: 1120,
        backgroundColor: 'rgba(8, 12, 16, 0.84)',
        border: '1px solid rgba(255, 255, 255, 0.22)',
        borderRadius: 6,
        padding: '16px 26px',
        opacity,
        pointerEvents: 'none',
      }}
    >
      <div style={{fontFamily: FONTS.mono, fontSize: 13, color: COLORS.phosphorAmber, marginBottom: 6}}>{header}</div>
      <div
        style={{
          fontFamily: typing ? FONTS.mono : FONTS.sans,
          fontSize: 24,
          lineHeight: 1.45,
          color: typing ? COLORS.phosphorAmber : '#CBD5E1',
          textShadow: typing ? `0 0 10px ${COLORS.phosphorAmber}88` : 'none',
        }}
      >
        {original.slice(0, Math.ceil(original.length * progress))}
      </div>
      <div style={{fontFamily: FONTS.sans, fontSize: 28, lineHeight: 1.4, color: '#FFFFFF', marginTop: 8}}>
        {translation}
      </div>
    </div>
  );
};
