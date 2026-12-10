import React from 'react';
import { interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONTS } from '../styles/theme';

export interface SourceCitationProps {
  label: string;
}

export const SourceCitation: React.FC<SourceCitationProps> = ({ label }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  if (!label) return null;

  const fadeIn = interpolate(frame, [0, 6], [0, 0.78], { extrapolateRight: 'clamp' });
  const fadeOut = interpolate(
    frame,
    [Math.max(6, durationInFrames - 6), durationInFrames],
    [0.78, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  return (
    <div
      style={{
        position: 'absolute',
        bottom: 24,
        left: 32,
        fontFamily: FONTS.sans,
        fontSize: 13,
        letterSpacing: 0.4,
        color: '#E5E7EB',
        backgroundColor: 'rgba(0, 0, 0, 0.45)',
        padding: '4px 10px',
        borderRadius: 3,
        opacity: Math.min(fadeIn, fadeOut),
        pointerEvents: 'none',
      }}
    >
      {label}
    </div>
  );
};
