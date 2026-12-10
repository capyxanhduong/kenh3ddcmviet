import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {CameraRig} from '../../styles/CameraRig';
import {COLORS, FERN_EASING, FONTS} from '../../styles/theme';
import type {ShotProps} from '../../types';

export type SplatterIcon = 'chess' | 'skull' | 'cash' | 'flask';

export type ChapterSplatterCardProps = {
  chapterNumber: 1 | 2 | 3 | 4;
  title: string;
  items?: {label: string; icon: SplatterIcon}[];
  activeIndex?: number;
};

const ICON_PATHS: Record<SplatterIcon, string> = {
  chess: 'M9 21h6M10 17h4l1-5-3-3-3 3 1 5zM12 3v3M9 6h6',
  skull: 'M12 3a7 7 0 0 0-7 7c0 2.7 1.5 4.8 3 5.8V19h8v-3.2c1.5-1 3-3.1 3-5.8a7 7 0 0 0-7-7zM9.5 11h.1M14.5 11h.1',
  cash: 'M3 6h18v12H3zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z',
  flask: 'M9 3h6M10 3v5l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 1.7-3l-5-9V3',
};

export const ChapterSplatterCard: React.FC<ShotProps<ChapterSplatterCardProps>> = ({
  chapterNumber,
  title,
  items = [],
  activeIndex,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const paperX = interpolate(frame, [0, 12], [-90, 0], {easing: FERN_EASING, extrapolateRight: 'clamp'});
  const splat = interpolate(frame, [0, 14], [0, 100], {easing: FERN_EASING, extrapolateRight: 'clamp'});
  const stamp = spring({frame: frame - 6, fps, from: 1.8, to: 1, config: {damping: 14, stiffness: 160}});
  const textOpacity = interpolate(frame, [6, 20], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <CameraRig durationInFrames={durationInFrames}>
      <AbsoluteFill style={{backgroundColor: COLORS.collageBg, justifyContent: 'center', alignItems: 'center'}}>
        {/* vết sơn: mask tròn lệch tâm nở dần */}
        <AbsoluteFill
          style={{
            background: `radial-gradient(ellipse 52% 34% at 38% 46%, ${COLORS.accentRed}55, transparent 70%)`,
            clipPath: `circle(${splat}% at 36% 48%)`,
          }}
        />
        <div
          style={{
            position: 'relative',
            padding: '54px 86px',
            minWidth: 980,
            backgroundColor: '#132026',
            borderLeft: `8px solid ${COLORS.accentRed}`,
            boxShadow: '0 24px 64px rgba(0,0,0,0.65)',
            clipPath: 'polygon(0 2%, 97% 0, 100% 8%, 98% 96%, 100% 100%, 3% 98%, 0 90%)',
            transform: `translateX(${paperX}px)`,
          }}
        >
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 24,
              fontWeight: 700,
              letterSpacing: 3,
              color: COLORS.accentRed,
              marginBottom: 16,
              transform: `scale(${stamp})`,
              transformOrigin: 'left center',
            }}
          >
            CHƯƠNG {String(chapterNumber).padStart(2, '0')}
          </div>
          <div style={{fontFamily: FONTS.display, fontSize: 64, fontWeight: 800, color: COLORS.textPrimary, lineHeight: 1.15, opacity: textOpacity}}>
            {title}
          </div>
          {items.length > 0 ? (
            <div style={{display: 'flex', flexWrap: 'wrap', gap: 20, marginTop: 36, maxWidth: 1100}}>
              {items.map((item, i) => {
                const active = activeIndex === undefined || activeIndex === i;
                const enter = interpolate(frame, [14 + i * 4, 24 + i * 4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
                const color = active ? COLORS.accentRed : COLORS.textPrimary;
                return (
                  <div key={item.label} style={{display: 'flex', alignItems: 'center', gap: 12, padding: '10px 18px', border: `2px solid ${color}`, opacity: enter * (active ? 1 : 0.4)}}>
                    <svg width={40} height={40} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={1.8}>
                      <path d={ICON_PATHS[item.icon]} />
                    </svg>
                    <span style={{fontFamily: FONTS.sans, fontSize: 24, color: COLORS.textPrimary}}>{item.label}</span>
                  </div>
                );
              })}
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
    </CameraRig>
  );
};
