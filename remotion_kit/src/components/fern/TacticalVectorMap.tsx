// 08_25D_TACTICAL_MAP: bản đồ địa hình phẳng, vùng đỏ loang mềm. Không viền vector, không lưới.
import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {TopRightBadge} from '../../overlays/TopRightBadge';
import {BIBLE, FERN_EASING, FONTS} from '../../styles/theme';
import type {Frame, Norm, ShotProps} from '../../types';
import {CLAMP} from './paper';

export type TacticalVectorMapProps = {
  mapSrc: string; // bản đồ địa hình (SVG hoặc ảnh) trong thư mục tập; đất sáng, biển tối
  variant: 'modern-dark' | 'vintage';
  regions?: {id: string; path: string; startFrame: Frame}[]; // path SVG theo khung 1920 x 1080
  markers: {id: string; label: string; x: Norm; y: Norm; appearAtFrame: Frame}[]; // có thể rỗng
  arcs?: {from: string; to: string; startFrame: Frame; endFrame: Frame}[];
  zoomTo?: {x: Norm; y: Norm; scale: number}; // zoom cận chậm về một điểm
  sourceId: string;
};

export const TacticalVectorMap: React.FC<ShotProps<TacticalVectorMapProps>> = ({
  mapSrc, variant, regions = [], markers, arcs = [], zoomTo, durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dark = variant === 'modern-dark';
  const t = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 1], {easing: FERN_EASING, ...CLAMP});
  const scale = 1 + ((zoomTo?.scale ?? 1.08) - 1) * t;
  const point = (id: string) => {
    const m = markers.find((item) => item.id === id);
    return m ? {x: m.x * 1920, y: m.y * 1080} : null;
  };

  return (
    <AbsoluteFill style={{backgroundColor: dark ? BIBLE.oceanDeep : BIBLE.mapPaper}}>
      <AbsoluteFill style={{transform: `scale(${scale})`, transformOrigin: `${(zoomTo?.x ?? 0.5) * 100}% ${(zoomTo?.y ?? 0.5) * 100}%`}}>
        <AbsoluteFill style={{background: dark ? `radial-gradient(circle at 50% 50%, ${BIBLE.ocean}, ${BIBLE.oceanDeep})` : BIBLE.mapPaper}} />
        {mapSrc ? <Img src={staticFile(mapSrc)} style={{position: 'absolute', width: 1920, height: 1080, objectFit: 'contain'}} /> : null}
        {/* multiply: đỏ bám lên địa hình sáng, gần như biến mất trên biển tối, giống loang mực */}
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', mixBlendMode: 'multiply'}}>
          <defs>
            {/* hai lớp: quầng ngoài rất mềm, lõi đậm hơn; mép méo theo nhiễu để không thành hình vector */}
            {[{id: 'bleed-halo', blur: 46}, {id: 'bleed-core', blur: 18}].map((f) => (
              <filter key={f.id} id={f.id} x="-60%" y="-60%" width="220%" height="220%">
                <feTurbulence type="fractalNoise" baseFrequency="0.014" numOctaves={4} seed={11} result="noise" />
                <feDisplacementMap in="SourceGraphic" in2="noise" scale={140} xChannelSelector="R" yChannelSelector="G" />
                <feGaussianBlur stdDeviation={f.blur} />
              </filter>
            ))}
          </defs>
          {regions.map((r) => {
            const grow = interpolate(frame, [r.startFrame, r.startFrame + 36], [0, 1], {easing: FERN_EASING, ...CLAMP});
            const layer = (filter: string, size: number, opacity: number) => (
              <g filter={`url(#${filter})`} opacity={opacity * grow}>
                <path d={r.path} fill={BIBLE.bleedRed} style={{transformBox: 'fill-box', transformOrigin: 'center', transform: `scale(${size * (0.6 + 0.4 * grow)})`}} />
              </g>
            );
            return (
              <React.Fragment key={r.id}>
                {layer('bleed-halo', 1, 0.7)}
                {layer('bleed-core', 0.62, 0.8)}
              </React.Fragment>
            );
          })}
        </svg>
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute'}}>
          {arcs.map((arc, i) => {
            const a = point(arc.from);
            const b = point(arc.to);
            if (!a || !b || frame < arc.startFrame) return null;
            const p = interpolate(frame, [arc.startFrame, Math.max(arc.startFrame + 1, arc.endFrame)], [0, 1], {easing: FERN_EASING, ...CLAMP});
            return (
              <path key={i} d={`M ${a.x} ${a.y} Q ${(a.x + b.x) / 2} ${Math.min(a.y, b.y) - 140} ${b.x} ${b.y}`} fill="none" stroke={BIBLE.redDeep} strokeWidth={4} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
            );
          })}
          {markers.map((m) => {
            if (frame < m.appearAtFrame) return null;
            const pop = spring({frame: frame - m.appearAtFrame, fps, config: {damping: 14}});
            return (
              <g key={m.id} transform={`translate(${m.x * 1920}, ${m.y * 1080})`}>
                <circle r={9 * pop} fill={BIBLE.redDeep} />
                <text x={22} y={11} fill={BIBLE.white} fontFamily={FONTS.sans} fontSize={32} fontWeight={600} style={{filter: 'drop-shadow(0 2px 6px rgba(0,0,0,0.95))'}}>{m.label}</text>
              </g>
            );
          })}
        </svg>
      </AbsoluteFill>
      <TopRightBadge kind="Simplified visualization" startFrame={0} endFrame={durationInFrames} />
    </AbsoluteFill>
  );
};
