import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {FERN_EASING, FONTS} from '../styles/theme';
import type {CreditRole} from '../types';

export type EndCreditsPanelProps = {
  roles: CreditRole[];
};

export const EndCreditsPanel: React.FC<EndCreditsPanelProps> = ({roles}) => {
  const frame = useCurrentFrame();
  const filled = roles.filter((r) => r.names.length > 0); // vai trò chưa có tên thì ẩn
  if (filled.length === 0) return null;
  const slide = interpolate(frame, [0, 14], [60, 0], {easing: FERN_EASING, extrapolateRight: 'clamp'});
  const opacity = interpolate(frame, [0, 10], [0, 1], {extrapolateRight: 'clamp'});

  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        bottom: 0,
        left: 0,
        width: '32%',
        backgroundColor: 'rgba(0, 0, 0, 0.6)',
        padding: '48px 56px',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        gap: 22,
        transform: `translateX(${slide}px)`,
        opacity,
      }}
    >
      {filled.map((r) => (
        <div key={r.role}>
          <div style={{fontFamily: FONTS.serif, fontSize: 16, color: '#C9CED6'}}>
            {r.role} · {r.roleVi}
          </div>
          <div style={{fontFamily: FONTS.sans, fontSize: 24, fontWeight: 600, color: '#FFFFFF'}}>
            {r.names.join(', ')}
          </div>
        </div>
      ))}
    </div>
  );
};
