// Chất liệu dùng chung cho các cảnh 2.5D: giấy xé, mặt bàn gỗ, ảnh in. Không có HUD, không lưới.
import React from 'react';
import {AbsoluteFill, Img, interpolate, random, staticFile} from 'remotion';
import {BIBLE} from '../../styles/theme';

export const CLAMP = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const fade = (frame: number, start: number, length = 12) =>
  interpolate(frame, [start, start + length], [0, 1], CLAMP);

// Mép giấy xé, tính theo phần trăm. depth là độ sâu răng xé.
export const tornClip = (seed: string, depth = 1.4) => {
  const points: string[] = [];
  const steps = 36;
  const wobble = (side: string, i: number) => random(`${seed}-${side}-${i}`) * depth;
  for (let i = 0; i < steps; i++) points.push(`${(i / steps) * 100}% ${wobble('t', i)}%`);
  for (let i = 0; i < steps; i++) points.push(`${100 - wobble('r', i)}% ${(i / steps) * 100}%`);
  for (let i = 0; i < steps; i++) points.push(`${100 - (i / steps) * 100}% ${100 - wobble('b', i)}%`);
  for (let i = 0; i < steps; i++) points.push(`${wobble('l', i)}% ${100 - (i / steps) * 100}%`);
  return `polygon(${points.join(', ')})`;
};

// Ảnh trong thư mục tập, chuyển đen trắng. src rỗng thì để ô xám.
export const Photo: React.FC<{src: string; grayscale?: boolean}> = ({src, grayscale = true}) => (
  <div style={{width: '100%', height: '100%', backgroundColor: BIBLE.photoEmpty, overflow: 'hidden'}}>
    {src ? (
      <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: grayscale ? 'grayscale(1) contrast(1.08)' : undefined}} />
    ) : null}
  </div>
);

// Ảnh in viền trắng ngà; corners=true thêm bốn góc dán ảnh kiểu album.
export const MountedPhoto: React.FC<{src: string; width: number; height: number; corners?: boolean}> = ({src, width, height, corners}) => (
  <div style={{position: 'relative', width, height, boxSizing: 'border-box', padding: width * 0.075, backgroundColor: BIBLE.photoPaper, boxShadow: '0 22px 44px rgba(0,0,0,0.6)'}}>
    <Photo src={src} />
    {corners
      ? [0, 1, 2, 3].map((i) => (
          <div
            key={i}
            style={{
              position: 'absolute', width: width * 0.13, height: width * 0.13, backgroundColor: BIBLE.photoMount,
              left: i % 2 === 0 ? -5 : undefined, right: i % 2 === 1 ? -5 : undefined,
              top: i < 2 ? -5 : undefined, bottom: i >= 2 ? -5 : undefined,
              clipPath: ['polygon(0 0,100% 0,0 100%)', 'polygon(0 0,100% 0,100% 100%)', 'polygon(0 0,100% 100%,0 100%)', 'polygon(100% 0,100% 100%,0 100%)'][i],
            }}
          />
        ))
      : null}
  </div>
);

// Mặt bàn gỗ tối vẽ bằng gradient; textureSrc (ảnh CC0 có trong sources.json) thì dùng ảnh thật.
export const WoodDesk: React.FC<{textureSrc?: string; children?: React.ReactNode}> = ({textureSrc, children}) => (
  <AbsoluteFill style={{backgroundColor: BIBLE.wood}}>
    {textureSrc ? (
      <Img src={staticFile(textureSrc)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover'}} />
    ) : (
      <svg width={1920} height={1080} style={{position: 'absolute', opacity: 0.55, mixBlendMode: 'multiply'}}>
        <filter id="wood-grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.0025 0.09" numOctaves={4} seed={7} />
          <feColorMatrix type="matrix" values="0 0 0 0 0.25  0 0 0 0 0.14  0 0 0 0 0.08  1.8 0 0 0 -0.35" />
        </filter>
        <rect width={1920} height={1080} filter="url(#wood-grain)" />
      </svg>
    )}
    <AbsoluteFill style={{background: `radial-gradient(circle at 50% 45%, rgba(0,0,0,0) 25%, ${BIBLE.woodDeep} 100%)`}} />
    {children}
  </AbsoluteFill>
);
