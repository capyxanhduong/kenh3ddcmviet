import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { COLORS, FONTS } from '../styles/theme';

export interface ForeignQuoteBubbleProps {
  speaker?: string;
  originalLanguageTag?: string;
  vietnameseText: string;
  charsPerFrame?: number;
}

export const ForeignQuoteBubble: React.FC<ForeignQuoteBubbleProps> = ({
  speaker,
  originalLanguageTag = 'Âm thanh gốc',
  vietnameseText,
  charsPerFrame = 0.9,
}) => {
  const frame = useCurrentFrame();
  const visibleChars = Math.min(vietnameseText.length, Math.floor(frame * charsPerFrame));
  const opacity = interpolate(frame, [0, 8], [0, 1], { extrapolateRight: 'clamp' });

  return (
    <div
      style={{
        position: 'absolute',
        bottom: 84,
        left: '50%',
        transform: 'translateX(-50%)',
        maxWidth: 1120,
        backgroundColor: 'rgba(8, 12, 16, 0.84)',
        border: '1px solid rgba(255, 255, 255, 0.22)',
        boxShadow: '0 0 24px rgba(57, 255, 20, 0.12)',
        borderRadius: 6,
        padding: '16px 26px',
        opacity,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          fontFamily: FONTS.mono,
          fontSize: 12,
          color: COLORS.phosphorAmber,
          textTransform: 'uppercase',
          letterSpacing: 1.2,
          marginBottom: 6,
        }}
      >
        {speaker ? `${speaker} • ${originalLanguageTag}` : originalLanguageTag}
      </div>
      <div
        style={{
          fontFamily: FONTS.mono,
          fontSize: 26,
          lineHeight: 1.45,
          color: '#F8FAFC',
          textShadow: '0 0 10px rgba(255,255,255,0.28)',
        }}
      >
        “{vietnameseText.slice(0, visibleChars)}”
      </div>
    </div>
  );
};
