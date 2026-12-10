import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {FONTS} from '../styles/theme';
import type {BadgeKind, Frame} from '../types';

export type TopRightBadgeProps = {
  kind: BadgeKind;
  startFrame: Frame;
  endFrame: Frame;
};

export const TopRightBadge: React.FC<TopRightBadgeProps> = ({kind, startFrame, endFrame}) => {
  const frame = useCurrentFrame();
  if (frame < startFrame || frame >= endFrame) return null;
  const opacity = interpolate(frame - startFrame, [0, 8], [0, 1], {extrapolateRight: 'clamp'});

  return (
    <div
      style={{
        position: 'absolute',
        top: 48,
        right: 48,
        fontFamily: FONTS.sans,
        fontSize: 13,
        fontWeight: kind === 'AD' ? 700 : 400,
        color: '#FFFFFF',
        backgroundColor: 'rgba(0, 0, 0, 0.6)',
        padding: '5px 12px',
        borderRadius: 4,
        opacity,
        pointerEvents: 'none',
      }}
    >
      {kind}
    </div>
  );
};
