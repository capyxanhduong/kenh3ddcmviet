import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { TopRightBadge } from '../../overlays/TopRightBadge';
import { CameraRig } from '../../styles/CameraRig';
import { COLORS, FERN_EASING, FONTS } from '../../styles/theme';

export interface MapMarker {
  x: number;
  y: number;
  label: string;
}

export interface MapArc {
  from: [number, number];
  to: [number, number];
}

export interface TacticalVectorMapProps {
  skin?: 'dark' | 'vintage';
  title?: string;
  markers: MapMarker[];
  arcs?: MapArc[];
}

export const TacticalVectorMap: React.FC<TacticalVectorMapProps> = ({
  skin = 'dark',
  title,
  markers,
  arcs = [],
}) => {
  const frame = useCurrentFrame();
  const isDark = skin === 'dark';
  const drawPct = interpolate(frame, [10, 55], [0, 1], {
    easing: FERN_EASING,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const pulse = 8 + Math.sin(frame * 0.25) * 3;

  return (
    <AbsoluteFill>
      <CameraRig startScale={1.0} endScale={1.05}>
        <AbsoluteFill
          style={{
            backgroundColor: isDark ? COLORS.collageBg : '#D9CCB0',
            backgroundImage: isDark
              ? 'radial-gradient(rgba(30,107,123,0.18) 1px, transparent 1px)'
              : 'radial-gradient(rgba(60,45,25,0.16) 1px, transparent 1px)',
            backgroundSize: '40px 40px',
          }}
        >
          <svg width={1920} height={1080} viewBox="0 0 1920 1080">
            {arcs.map((arc, idx) => {
              const [x1, y1] = arc.from;
              const [x2, y2] = arc.to;
              const cx = (x1 + x2) / 2;
              const cy = Math.min(y1, y2) - 120;
              const d = `M ${x1} ${y1} Q ${cx} ${cy} ${x2} ${y2}`;
              return (
                <path
                  key={idx}
                  d={d}
                  fill="none"
                  stroke={COLORS.accentRed}
                  strokeWidth={4}
                  strokeDasharray={1600}
                  strokeDashoffset={1600 * (1 - drawPct)}
                  style={{ filter: 'drop-shadow(0 0 8px rgba(217,43,43,0.75))' }}
                />
              );
            })}

            {markers.map((m, idx) => (
              <g key={idx} transform={`translate(${m.x}, ${m.y})`}>
                <circle r={pulse + 8} fill="rgba(217,43,43,0.22)" />
                <circle r={7} fill={COLORS.accentRed} stroke="#FFFFFF" strokeWidth={2} />
                <text
                  x={18}
                  y={6}
                  fill={isDark ? COLORS.textPrimary : '#1F1A14'}
                  fontFamily={FONTS.mono}
                  fontSize={22}
                  fontWeight={700}
                >
                  {m.label}
                </text>
              </g>
            ))}
          </svg>

          {title ? (
            <div
              style={{
                position: 'absolute',
                top: 36,
                left: 48,
                fontFamily: FONTS.display,
                fontSize: 34,
                fontWeight: 800,
                color: isDark ? COLORS.textPrimary : '#1F1A14',
                letterSpacing: 1,
              }}
            >
              {title}
            </div>
          ) : null}
        </AbsoluteFill>
      </CameraRig>
      <TopRightBadge text="Simplified visualization" />
    </AbsoluteFill>
  );
};
