import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {CameraRig} from '../../styles/CameraRig';
import {COLORS, FERN_EASING, FONTS} from '../../styles/theme';
import type {ShotProps} from '../../types';

export type PressHighlightCardProps = {
  outlet: string;
  headline: string;
  date: string;
  excerpt?: string;
  highlights: string[];
  tiltDeg?: number;
  sourceId: string;
};

const escapeRegExp = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

export const PressHighlightCard: React.FC<ShotProps<PressHighlightCardProps>> = ({
  outlet,
  headline,
  date,
  excerpt,
  highlights,
  tiltDeg = -4,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const cardIn = interpolate(frame, [0, 16], [0, 1], {easing: FERN_EASING, extrapolateRight: 'clamp'});

  // Nét cọ quét từ frame 18, mỗi highlight cách nhau 10 frame.
  const render = (text: string) => {
    if (!highlights.length) return text;
    const parts = text.split(new RegExp(`(${highlights.map(escapeRegExp).join('|')})`, 'gi'));
    return parts.map((part, i) => {
      const index = highlights.findIndex((h) => h.toLowerCase() === part.toLowerCase());
      if (index < 0) return <span key={i}>{part}</span>;
      const start = 18 + index * 10;
      const pct = interpolate(frame, [start, start + 16], [0, 100], {easing: FERN_EASING, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
      return (
        <span
          key={i}
          style={{
            backgroundImage: `linear-gradient(90deg, rgba(217, 43, 43, 0.78) ${pct}%, transparent ${pct}%)`,
            color: pct > 40 ? '#FFFFFF' : COLORS.paperInk,
            boxDecorationBreak: 'clone',
            WebkitBoxDecorationBreak: 'clone',
            padding: '0 4px',
          }}
        >
          {part}
        </span>
      );
    });
  };

  return (
    <CameraRig durationInFrames={durationInFrames}>
      <AbsoluteFill style={{backgroundColor: COLORS.collageBg, justifyContent: 'center', alignItems: 'center'}}>
        <div
          style={{
            width: 1180,
            backgroundColor: COLORS.paperLight,
            color: COLORS.paperInk,
            padding: '54px 68px',
            boxShadow: '0 32px 80px rgba(0,0,0,0.75)',
            transform: `translateY(${(1 - cardIn) * 40}px) rotate(${tiltDeg * cardIn}deg)`,
            opacity: cardIn,
          }}
        >
          <div style={{display: 'flex', justifyContent: 'space-between', borderBottom: '2px solid #222', paddingBottom: 12, marginBottom: 24, fontFamily: FONTS.mono, fontSize: 18, fontWeight: 700, textTransform: 'uppercase'}}>
            <span>{outlet}</span>
            <span style={{color: '#555'}}>{date}</span>
          </div>
          <div style={{fontFamily: FONTS.serif, fontSize: 44, fontWeight: 700, lineHeight: 1.35}}>{render(headline)}</div>
          {excerpt ? (
            <div style={{fontFamily: FONTS.serif, fontSize: 28, lineHeight: 1.65, color: '#262626', marginTop: 24}}>{render(excerpt)}</div>
          ) : null}
        </div>
      </AbsoluteFill>
    </CameraRig>
  );
};
