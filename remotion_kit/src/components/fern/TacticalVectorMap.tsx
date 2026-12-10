import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {TopRightBadge} from '../../overlays/TopRightBadge';
import {CameraRig} from '../../styles/CameraRig';
import {COLORS, FERN_EASING, FONTS} from '../../styles/theme';
import type {Frame, Norm, ShotProps} from '../../types';

export type TacticalVectorMapProps = {
  mapSrc: string; // SVG trong thư mục public (thư mục tập); rỗng thì chỉ vẽ lưới nền
  variant: 'modern-dark' | 'vintage';
  regions?: {id: string; path: string; startFrame: Frame}[]; // path SVG theo khung 1920 x 1080
  markers: {id: string; label: string; x: Norm; y: Norm; appearAtFrame: Frame}[];
  arcs?: {from: string; to: string; startFrame: Frame; endFrame: Frame}[];
  sourceId: string;
};

export const TacticalVectorMap: React.FC<ShotProps<TacticalVectorMapProps>> = ({
  mapSrc,
  variant,
  regions = [],
  markers,
  arcs = [],
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dark = variant === 'modern-dark';
  const ink = dark ? COLORS.textPrimary : '#1F1A14';
  const point = (id: string) => {
    const m = markers.find((item) => item.id === id);
    return m ? {x: m.x * 1920, y: m.y * 1080} : null;
  };

  return (
    <AbsoluteFill>
      <CameraRig durationInFrames={durationInFrames}>
        <AbsoluteFill
          style={{
            backgroundColor: dark ? COLORS.collageBg : '#D9CBB0',
            backgroundImage: `radial-gradient(${dark ? 'rgba(30,107,123,0.35)' : 'rgba(60,45,25,0.22)'} 1px, transparent 1px)`,
            backgroundSize: '40px 40px',
          }}
        >
          {mapSrc ? <Img src={staticFile(mapSrc)} style={{position: 'absolute', width: 1920, height: 1080, objectFit: 'contain'}} /> : null}
          <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute'}}>
            {regions.map((r) => (
              <path key={r.id} d={r.path} fill={COLORS.accentRed} opacity={interpolate(frame, [r.startFrame, r.startFrame + 15], [0, 0.4], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
            ))}
            {arcs.map((arc, i) => {
              const a = point(arc.from);
              const b = point(arc.to);
              if (!a || !b || frame < arc.startFrame) return null;
              const t = interpolate(frame, [arc.startFrame, Math.max(arc.startFrame + 1, arc.endFrame)], [0, 1], {easing: FERN_EASING, extrapolateRight: 'clamp'});
              return (
                <path
                  key={i}
                  d={`M ${a.x} ${a.y} Q ${(a.x + b.x) / 2} ${Math.min(a.y, b.y) - 140} ${b.x} ${b.y}`}
                  fill="none"
                  stroke={COLORS.accentRed}
                  strokeWidth={4}
                  pathLength={1}
                  strokeDasharray={1}
                  strokeDashoffset={1 - t}
                  style={dark ? {filter: 'drop-shadow(0 0 8px rgba(217,43,43,0.75))'} : undefined}
                />
              );
            })}
            {markers.map((m) => {
              if (frame < m.appearAtFrame) return null;
              const pop = spring({frame: frame - m.appearAtFrame, fps, config: {damping: 12}});
              const ping = ((frame - m.appearAtFrame) % 30) / 30;
              return (
                <g key={m.id} transform={`translate(${m.x * 1920}, ${m.y * 1080})`}>
                  <circle r={10 * (1 + 1.2 * ping)} fill="none" stroke={COLORS.accentRed} strokeWidth={2} opacity={0.6 * (1 - ping)} />
                  <circle r={12 * pop} fill={COLORS.accentRed} stroke="#FFFFFF" strokeWidth={3} />
                  <text x={26} y={14} fill={ink} fontFamily={FONTS.mono} fontSize={42} fontWeight={700} style={dark ? {filter: 'drop-shadow(0 3px 5px rgba(0,0,0,0.95)) drop-shadow(0 0 10px rgba(0,0,0,0.85))'} : undefined}>{m.label}</text>
                </g>
              );
            })}
          </svg>
        </AbsoluteFill>
      </CameraRig>
      <TopRightBadge kind="Simplified visualization" startFrame={0} endFrame={durationInFrames} />
    </AbsoluteFill>
  );
};
