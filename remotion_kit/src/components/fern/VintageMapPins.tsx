// 09_25D_VINTAGE_MAP_PINS: bản đồ giấy gấp trên bàn gỗ, ảnh chân dung, chỉ đỏ nối hai điểm.
import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {BIBLE, FERN_EASING, FONTS} from '../../styles/theme';
import type {Frame, Norm, ShotProps} from '../../types';
import {CLAMP, MountedPhoto, WoodDesk, fade} from './paper';

export type VintageMapPinsProps = {
  mapSrc: string; // bản đồ cổ (public domain) trong thư mục tập
  photos: {src: string; x: Norm; y: Norm; caption?: string; appearAtFrame?: Frame}[];
  route?: {x: Norm; y: Norm}[]; // các điểm của đường chỉ đỏ, theo khung hình
  routeStartFrame?: Frame;
  textureSrc?: string;
  sourceId: string;
};

export const VintageMapPins: React.FC<ShotProps<VintageMapPinsProps>> = ({
  mapSrc, photos, route = [], routeStartFrame = 30, textureSrc, durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const pan = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 1], CLAMP);
  const draw = interpolate(frame, [routeStartFrame, routeStartFrame + 60], [0, 1], {easing: FERN_EASING, ...CLAMP});
  const d = route.map((p, i) => `${i ? 'L' : 'M'} ${p.x * 1920} ${p.y * 1080}`).join(' ');
  const ends = route.length > 1 ? [route[0], route[route.length - 1]] : [];

  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(1.06) translateX(${(0.5 - pan) * 60}px)`}}>
        <WoodDesk textureSrc={textureSrc}>
          <div style={{position: 'absolute', left: 260, top: 72, width: 1400, height: 936, backgroundColor: BIBLE.mapPaper, boxShadow: '0 30px 70px rgba(0,0,0,0.65)', overflow: 'hidden'}}>
            {mapSrc ? <Img src={staticFile(mapSrc)} style={{position: 'absolute', inset: 28, width: 1344, height: 880, objectFit: 'cover', mixBlendMode: 'multiply'}} /> : null}
            {/* nếp gấp giấy */}
            {[0.25, 0.5, 0.75].map((x) => (
              <div key={x} style={{position: 'absolute', top: 0, bottom: 0, left: `${x * 100}%`, width: 26, background: 'linear-gradient(90deg, transparent, rgba(0,0,0,0.12), rgba(255,255,255,0.25), transparent)'}} />
            ))}
            <div style={{position: 'absolute', left: 0, right: 0, top: '50%', height: 22, background: 'linear-gradient(180deg, transparent, rgba(0,0,0,0.12), rgba(255,255,255,0.25), transparent)'}} />
          </div>
          <svg width={1920} height={1080} style={{position: 'absolute'}}>
            {route.length > 1 ? <path d={d} fill="none" stroke={BIBLE.thread} strokeWidth={4} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} /> : null}
            {ends.map((p, i) => (
              <circle key={i} cx={p.x * 1920} cy={p.y * 1080} r={9} fill={BIBLE.thread} opacity={fade(frame, routeStartFrame + i * 56, 6)} />
            ))}
          </svg>
          {photos.map((photo, i) => {
            const enter = fade(frame, photo.appearAtFrame ?? i * 12, 14);
            return (
              <div key={i} style={{position: 'absolute', left: photo.x * 1920 - 120, top: photo.y * 1080 - 155, opacity: enter, transform: `translateY(${(1 - enter) * -24}px)`}}>
                <MountedPhoto src={photo.src} width={240} height={310} corners />
                {photo.caption ? <div style={{marginTop: 14, textAlign: 'center', fontFamily: FONTS.serif, fontSize: 24, color: BIBLE.ink, textShadow: `0 0 8px ${BIBLE.mapPaper}`}}>{photo.caption}</div> : null}
              </div>
            );
          })}
        </WoodDesk>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
