import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { FONTS } from '../styles/theme';

export interface TopRightBadgeProps {
  text: '' | 'Simplified visualization' | 'AD';
}

export const TopRightBadge: React.FC<TopRightBadgeProps> = ({ text }) => {
  const frame = useCurrentFrame();
  if (!text) return null;

  const opacity = interpolate(frame, [0, 8], [0, 0.85], { extrapolateRight: 'clamp' });
  const isAd = text === 'AD';

  return (
    <div
      style={{
        position: 'absolute',
        top: 24,
        right: 32,
        fontFamily: FONTS.mono,
        fontSize: isAd ? 15 : 13,
        fontWeight: isAd ? 700 : 400,
        letterSpacing: isAd ? 1.5 : 0.4,
        color: '#F2F4F7',
        border: isAd ? '1.5px solid rgba(255,255,255,0.75)' : '1px solid rgba(255,255,255,0.28)',
        backgroundColor: 'rgba(11, 20, 24, 0.65)',
        padding: isAd ? '4px 12px' : '5px 12px',
        borderRadius: 3,
        opacity,
        pointerEvents: 'none',
      }}
    >
      {text}
    </div>
  );
};
