import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {CameraRig} from '../../styles/CameraRig';
import {COLORS, FERN_EASING, FONTS} from '../../styles/theme';
import type {ShotProps} from '../../types';

export type PhosphorCrtHudProps = {
  phosphor: 'green' | 'amber';
  mode: 'bars' | 'columns' | 'formula' | 'globe' | 'blast';
  title: string;
  data?: {label: string; value: number; unit: string}[];
  formula?: string;
  shockwaveLaps?: number;
  sourceId: string;
};

export const PhosphorCrtHud: React.FC<ShotProps<PhosphorCrtHudProps>> = ({
  phosphor,
  mode,
  title,
  data = [],
  formula = '',
  shockwaveLaps = 3,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const color = phosphor === 'green' ? COLORS.phosphorGreen : COLORS.phosphorAmber;
  const power = interpolate(frame, [0, 10], [0.01, 1], {easing: FERN_EASING, extrapolateRight: 'clamp'});
  const max = Math.max(1, ...data.map((d) => d.value));
  const grow = (i: number) =>
    interpolate(frame, [8 + i * 4, 40 + i * 4], [0, 1], {easing: FERN_EASING, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const label = (d: {value: number; unit: string}, g: number) => `${Math.round(d.value * g).toLocaleString('vi-VN')} ${d.unit}`;

  let body: React.ReactNode;
  if (mode === 'formula') {
    body = <div style={{fontSize: 48, fontWeight: 700, textAlign: 'center', padding: '80px 0', minHeight: 220}}>{formula.slice(0, Math.max(0, frame - 10))}</div>;
  } else if (mode === 'bars') {
    body = (
      <div style={{display: 'flex', flexDirection: 'column', gap: 26}}>
        {data.map((d, i) => (
          <div key={d.label}>
            <div style={{display: 'flex', justifyContent: 'space-between', fontSize: 26, marginBottom: 8}}>
              <span>{d.label}</span>
              <span>{label(d, grow(i))}</span>
            </div>
            <div style={{height: 24, backgroundColor: `${color}22`}}>
              <div style={{width: `${(d.value / max) * 100 * grow(i)}%`, height: '100%', backgroundColor: color}} />
            </div>
          </div>
        ))}
      </div>
    );
  } else if (mode === 'columns') {
    body = (
      <div style={{display: 'flex', alignItems: 'flex-end', justifyContent: 'space-around', height: 560}}>
        {data.map((d, i) => (
          <div key={d.label} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10}}>
            <span style={{fontSize: 24}}>{label(d, grow(i))}</span>
            <div style={{width: 120, height: (d.value / max) * 440 * grow(i), backgroundColor: color}} />
            <span style={{fontSize: 22}}>{d.label}</span>
          </div>
        ))}
      </div>
    );
  } else if (mode === 'globe') {
    const lap = interpolate(frame, [10, Math.max(11, durationInFrames - 10)], [0, shockwaveLaps], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    const t = lap >= shockwaveLaps ? 1 : lap % 1;
    body = (
      <svg width="100%" height={580} viewBox="-300 -290 600 580">
        <circle r={260} fill="none" stroke={color} strokeWidth={3} />
        {[-160, -80, 0, 80, 160].map((y) => (
          <ellipse key={y} cy={y} rx={Math.sqrt(260 * 260 - y * y)} ry={18} fill="none" stroke={color} opacity={0.4} />
        ))}
        {[60, 140, 220].map((rx) => (
          <ellipse key={rx} rx={rx} ry={260} fill="none" stroke={color} opacity={0.4} />
        ))}
        <ellipse rx={Math.abs(Math.cos(t * Math.PI * 2) * 250)} ry={262} fill="none" stroke={COLORS.accentRed} strokeWidth={8} />
        <text y={285} textAnchor="middle" fill={color} fontSize={22}>{`${Math.min(shockwaveLaps, Math.floor(lap))} / ${shockwaveLaps}`}</text>
      </svg>
    );
  } else {
    // blast: bán kính tỉ lệ với căn bậc ba của sức nổ
    body = (
      <svg width="100%" height={580} viewBox="-600 -290 1200 580">
        {data.map((d, i) => {
          const r = 270 * Math.cbrt(d.value / max) * grow(i);
          return (
            <g key={d.label}>
              <circle r={r} fill={`${color}18`} stroke={color} strokeWidth={3} />
              <text x={320} y={-220 + i * 48} fill={color} fontSize={24}>{`${d.label}: ${label(d, 1)}`}</text>
              <line x1={r * 0.7} y1={-r * 0.7} x2={310} y2={-228 + i * 48} stroke={color} opacity={0.5} />
            </g>
          );
        })}
      </svg>
    );
  }

  return (
    <CameraRig durationInFrames={durationInFrames}>
      <AbsoluteFill style={{backgroundColor: COLORS.crtBg, color, fontFamily: FONTS.mono, padding: 96, justifyContent: 'center', textShadow: `0 0 8px ${color}`}}>
        <div style={{border: `2px solid ${color}`, boxShadow: `0 0 28px ${color}33, inset 0 0 24px ${color}22`, padding: '40px 56px', transform: `scaleY(${power})`}}>
          <div style={{fontSize: 32, fontWeight: 700, letterSpacing: 3, textTransform: 'uppercase', borderBottom: `1px solid ${color}66`, paddingBottom: 16, marginBottom: 32}}>{title}</div>
          {body}
        </div>
        <AbsoluteFill style={{backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.25) 0px, rgba(0,0,0,0.25) 1px, transparent 1px, transparent 3px)', pointerEvents: 'none'}} />
      </AbsoluteFill>
    </CameraRig>
  );
};
