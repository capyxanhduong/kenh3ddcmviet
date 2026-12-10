import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { CameraRig } from '../../styles/CameraRig';
import { COLORS, FERN_EASING, FONTS } from '../../styles/theme';

export type SplatterIconType = 'chess' | 'skull' | 'cash' | 'flask' | 'none';

export interface ChapterSplatterCardProps {
  chapterNumber: number;
  title: string;
  subtitle?: string;
  iconType?: SplatterIconType;
  accentColor?: string;
}

const renderIcon = (iconType: SplatterIconType, color: string) => {
  const common = { width: 52, height: 52, viewBox: '0 0 24 24', fill: 'none', stroke: color, strokeWidth: 1.8 };
  switch (iconType) {
    case 'chess':
      return (
        <svg {...common}>
          <path d="M9 21h6M10 17h4l1-5-3-3-3 3 1 5zM12 3v3M9 6h6" />
        </svg>
      );
    case 'skull':
      return (
        <svg {...common}>
          <path d="M12 3a7 7 0 0 0-7 7c0 2.7 1.5 4.8 3 5.8V19h8v-3.2c1.5-1 3-3.1 3-5.8a7 7 0 0 0-7-7z" />
          <circle cx="9.5" cy="11" r="1.2" fill={color} />
          <circle cx="14.5" cy="11" r="1.2" fill={color} />
        </svg>
      );
    case 'cash':
      return (
        <svg {...common}>
          <rect x="3" y="6" width="18" height="12" rx="2" />
          <circle cx="12" cy="12" r="3" />
        </svg>
      );
    case 'flask':
      return (
        <svg {...common}>
          <path d="M9 3h6M10 3v5l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 1.7-3l-5-9V3" />
        </svg>
      );
    default:
      return null;
  }
};

export const ChapterSplatterCard: React.FC<ChapterSplatterCardProps> = ({
  chapterNumber,
  title,
  subtitle,
  iconType = 'none',
  accentColor = COLORS.accentRed,
}) => {
  const frame = useCurrentFrame();
  const revealPct = interpolate(frame, [0, 18], [0, 100], {
    easing: FERN_EASING,
    extrapolateRight: 'clamp',
  });
  const textY = interpolate(frame, [6, 22], [28, 0], {
    easing: FERN_EASING,
    extrapolateRight: 'clamp',
  });
  const textOpacity = interpolate(frame, [6, 20], [0, 1], { extrapolateRight: 'clamp' });

  return (
    <CameraRig startScale={1.0} endScale={1.04}>
      <AbsoluteFill
        style={{
          backgroundColor: COLORS.collageBg,
          justifyContent: 'center',
          alignItems: 'center',
          padding: 120,
        }}
      >
        <div
          style={{
            position: 'relative',
            padding: '54px 86px',
            backgroundColor: '#132026',
            borderLeft: `8px solid ${accentColor}`,
            boxShadow: '0 24px 64px rgba(0,0,0,0.65)',
            clipPath: `polygon(0 0, ${revealPct}% 0, ${Math.max(0, revealPct - 2)}% 100%, 0 100%)`,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 20, marginBottom: 16 }}>
            {renderIcon(iconType, accentColor)}
            <span
              style={{
                fontFamily: FONTS.mono,
                fontSize: 22,
                fontWeight: 700,
                letterSpacing: 3,
                color: accentColor,
                textTransform: 'uppercase',
              }}
            >
              CHƯƠNG {String(chapterNumber).padStart(2, '0')}
            </span>
          </div>

          <div
            style={{
              fontFamily: FONTS.display,
              fontSize: 64,
              fontWeight: 800,
              color: COLORS.textPrimary,
              lineHeight: 1.15,
              transform: `translateY(${textY}px)`,
              opacity: textOpacity,
            }}
          >
            {title}
          </div>

          {subtitle ? (
            <div
              style={{
                marginTop: 18,
                fontFamily: FONTS.sans,
                fontSize: 26,
                color: COLORS.textMuted,
                opacity: textOpacity,
              }}
            >
              {subtitle}
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
    </CameraRig>
  );
};
