// Thẻ lời khai: chân dung đen trắng viền giấy xé bên trái, lời khai kẹp giữa hai gạch trắng bên phải.
// Tham chiếu: research/ref_frames/lemmino_keyframes/03_testimony_marina_curtain_rods.jpg
import React from 'react';
import {AbsoluteFill, Img, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {TornLabel} from '../../overlays/TornNameTag';
import {CameraRig} from '../../styles/CameraRig';
import {FERN_EASING, FONTS} from '../../styles/theme';
import type {ShotProps} from '../../types';

export type TestimonyQuoteCardProps = {
  photoSrc: string; // ảnh chân dung trong thư mục tập; rỗng thì để khung trống
  name: string;
  quote: string;
  highlight?: string; // cụm từ khóa nằm trong quote, có thanh sáng đỏ chạy phía sau
  attribution: string;
  date: string;
  sourceId: string;
};

const CLAMP = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Mép giấy xé quanh ảnh, tính theo phần trăm.
const tornClip = (seed: string) => {
  const points: string[] = [];
  const steps = 40;
  const wobble = (side: string, i: number) => random(`${seed}-${side}-${i}`) * 0.9;
  for (let i = 0; i < steps; i++) points.push(`${(i / steps) * 100}% ${wobble('t', i)}%`);
  for (let i = 0; i < steps; i++) points.push(`${100 - wobble('r', i)}% ${(i / steps) * 100}%`);
  for (let i = 0; i < steps; i++) points.push(`${100 - (i / steps) * 100}% ${100 - wobble('b', i)}%`);
  for (let i = 0; i < steps; i++) points.push(`${wobble('l', i)}% ${100 - (i / steps) * 100}%`);
  return `polygon(${points.join(', ')})`;
};

const Rule: React.FC<{progress: number}> = ({progress}) => (
  <div style={{flex: 1, height: 2, backgroundColor: '#FFFFFF', transform: `scaleX(${progress})`, transformOrigin: 'left'}} />
);

export const TestimonyQuoteCard: React.FC<ShotProps<TestimonyQuoteCardProps>> = ({photoSrc, name, quote, highlight, attribution, date, durationInFrames}) => {
  const frame = useCurrentFrame();
  const enter = interpolate(frame, [0, 14], [0, 1], {easing: FERN_EASING, extrapolateRight: 'clamp'});
  const lines = interpolate(frame, [6, 24], [0, 1], {easing: FERN_EASING, ...CLAMP});
  const text = interpolate(frame, [12, 28], [0, 1], CLAMP);
  const glow = interpolate(frame, [30, 54], [0, 100], {easing: FERN_EASING, ...CLAMP});
  const at = highlight ? quote.toLowerCase().indexOf(highlight.toLowerCase()) : -1;

  return (
    <AbsoluteFill>
      <CameraRig durationInFrames={durationInFrames}>
        <AbsoluteFill style={{background: 'radial-gradient(circle at 55% 50%, #1D1D1D 0%, #111111 65%, #0A0A0A 100%)'}}>
          <div style={{position: 'absolute', left: 180, top: 190, width: 500, height: 700, opacity: enter, transform: `translateX(${(1 - enter) * -40}px)`, filter: 'drop-shadow(0 0 28px rgba(255,255,255,0.45))'}}>
            <div style={{position: 'absolute', inset: 0, backgroundColor: '#F4F2EC', clipPath: tornClip(`${name}-paper`)}} />
            <div style={{position: 'absolute', inset: 16, backgroundColor: '#3A3A3A', overflow: 'hidden'}}>
              {photoSrc ? <Img src={staticFile(photoSrc)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(1) contrast(1.12)'}} /> : null}
            </div>
          </div>
          <div style={{position: 'absolute', left: 430, top: 868, transform: 'translate(-50%, -50%)', opacity: enter}}>
            <TornLabel label={name} fontSize={34} pointer={false} />
          </div>

          <div style={{position: 'absolute', left: 800, right: 150, top: 150, bottom: 110, display: 'flex', flexDirection: 'column', justifyContent: 'center', color: '#FFFFFF', fontFamily: FONTS.mono}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 28}}>
              <span style={{fontFamily: FONTS.serif, fontSize: 110, fontWeight: 700, lineHeight: 0.5, paddingTop: 36}}>“</span>
              <Rule progress={lines} />
            </div>
            <div style={{fontSize: 40, lineHeight: 1.85, margin: '44px 0', opacity: text}}>
              {at < 0 ? (
                quote
              ) : (
                <>
                  {quote.slice(0, at)}
                  <span style={{position: 'relative', whiteSpace: 'nowrap'}}>
                    <span style={{position: 'absolute', left: -14, top: 4, bottom: 4, width: `calc(${glow}% + ${glow * 0.28}px)`, backgroundColor: 'rgba(217, 56, 41, 0.45)', filter: 'blur(8px)'}} />
                    <span style={{position: 'relative'}}>{quote.slice(at, at + (highlight as string).length)}</span>
                  </span>
                  {quote.slice(at + (highlight as string).length)}
                </>
              )}
            </div>
            <div style={{display: 'flex', alignItems: 'center', gap: 28}}>
              <Rule progress={lines} />
              <span style={{fontFamily: FONTS.serif, fontSize: 110, fontWeight: 700, lineHeight: 0.5, paddingTop: 36}}>”</span>
            </div>
            <div style={{fontSize: 28, lineHeight: 1.7, color: '#BDBDBD', marginTop: 28, opacity: text}}>
              <div>{attribution}</div>
              <div>{date}</div>
            </div>
          </div>
        </AbsoluteFill>
      </CameraRig>
    </AbsoluteFill>
  );
};
