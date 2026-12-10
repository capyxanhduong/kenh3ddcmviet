import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { COLORS, FERN_EASING, FONTS } from '../styles/theme';

export interface CreditEntry {
  role: string;
  name: string;
}

export interface EndCreditsPanelProps {
  channelName?: string;
  credits: CreditEntry[];
}

export const EndCreditsPanel: React.FC<EndCreditsPanelProps> = ({
  channelName = 'kenh3ddcmviet',
  credits,
}) => {
  const frame = useCurrentFrame();
  const slideX = interpolate(frame, [0, 20], [-420, 0], {
    easing: FERN_EASING,
    extrapolateRight: 'clamp',
  });
  const opacity = interpolate(frame, [0, 16], [0, 1], { extrapolateRight: 'clamp' });

  return (
    <div
      style={{
        position: 'absolute',
        top: 64,
        bottom: 64,
        left: 48,
        width: 390,
        backgroundColor: 'rgba(11, 20, 24, 0.82)',
        borderLeft: `3px solid ${COLORS.accentRed}`,
        padding: '32px 28px',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        transform: `translateX(${slideX}px)`,
        opacity,
      }}
    >
      <div
        style={{
          fontFamily: FONTS.display,
          fontSize: 22,
          fontWeight: 800,
          letterSpacing: 1.5,
          color: COLORS.textPrimary,
          textTransform: 'uppercase',
          marginBottom: 18,
        }}
      >
        {channelName}
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
        {credits.map((item, idx) => (
          <div key={idx} style={{ display: 'flex', flexDirection: 'column' }}>
            <span
              style={{
                fontFamily: FONTS.mono,
                fontSize: 11,
                textTransform: 'uppercase',
                letterSpacing: 1.1,
                color: COLORS.textMuted,
              }}
            >
              {item.role}
            </span>
            <span
              style={{
                fontFamily: FONTS.sans,
                fontSize: 16,
                fontWeight: 600,
                color: COLORS.textPrimary,
              }}
            >
              {item.name}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};
