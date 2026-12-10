import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { CameraRig } from '../../styles/CameraRig';
import { COLORS, FERN_EASING, FONTS } from '../../styles/theme';

export interface PressHighlightCardProps {
  outletName: string;
  date: string;
  headline: string;
  excerpt: string;
  highlightPhrases: string[];
  highlightStartFrame?: number;
}

export const PressHighlightCard: React.FC<PressHighlightCardProps> = ({
  outletName,
  date,
  headline,
  excerpt,
  highlightPhrases,
  highlightStartFrame = 18,
}) => {
  const frame = useCurrentFrame();
  const cardIn = interpolate(frame, [0, 16], [0, 1], {
    easing: FERN_EASING,
    extrapolateRight: 'clamp',
  });
  const highlightProgress = interpolate(
    frame,
    [highlightStartFrame, highlightStartFrame + 18],
    [0, 100],
    { easing: FERN_EASING, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  const renderHighlightedText = () => {
    if (!highlightPhrases.length) return excerpt;
    const escaped = highlightPhrases.map((p) => p.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
    const regex = new RegExp(`(${escaped.join('|')})`, 'gi');
    const parts = excerpt.split(regex);

    return parts.map((part, i) => {
      const isMatch = highlightPhrases.some((p) => p.toLowerCase() === part.toLowerCase());
      if (!isMatch) return <span key={i}>{part}</span>;
      return (
        <span
          key={i}
          style={{
            position: 'relative',
            display: 'inline',
            padding: '2px 6px',
            backgroundImage: `linear-gradient(90deg, rgba(217, 43, 43, 0.78) ${highlightProgress}%, transparent ${highlightProgress}%)`,
            color: highlightProgress > 40 ? '#FFFFFF' : COLORS.paperInk,
            borderRadius: 2,
          }}
        >
          {part}
        </span>
      );
    });
  };

  return (
    <CameraRig startScale={1.0} endScale={1.06}>
      <AbsoluteFill
        style={{
          backgroundColor: COLORS.collageBg,
          justifyContent: 'center',
          alignItems: 'center',
          perspective: 1200,
        }}
      >
        <div
          style={{
            width: 1180,
            backgroundColor: COLORS.paperLight,
            color: COLORS.paperInk,
            padding: '54px 68px',
            boxShadow: '0 32px 80px rgba(0,0,0,0.75)',
            transform: `rotateX(6deg) rotateY(-4deg) rotateZ(-1.2deg) translateY(${(1 - cardIn) * 40}px)`,
            opacity: cardIn,
          }}
        >
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              borderBottom: '2px solid #222',
              paddingBottom: 12,
              marginBottom: 24,
              fontFamily: FONTS.mono,
              fontSize: 18,
              fontWeight: 700,
              textTransform: 'uppercase',
            }}
          >
            <span>{outletName}</span>
            <span style={{ color: '#555' }}>{date}</span>
          </div>

          <div
            style={{
              fontFamily: FONTS.serif,
              fontSize: 44,
              fontWeight: 700,
              lineHeight: 1.25,
              marginBottom: 24,
            }}
          >
            {headline}
          </div>

          <div
            style={{
              fontFamily: FONTS.serif,
              fontSize: 28,
              lineHeight: 1.65,
              color: '#262626',
            }}
          >
            {renderHighlightedText()}
          </div>
        </div>
      </AbsoluteFill>
    </CameraRig>
  );
};
