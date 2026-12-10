import React from 'react';
import { AbsoluteFill } from 'remotion';

export interface CensorBox {
  x: number;
  y: number;
  w: number;
  h: number;
  blurPx?: number;
}

export interface CensorPixelMaskProps {
  boxes: CensorBox[];
}

export const CensorPixelMask: React.FC<CensorPixelMaskProps> = ({ boxes }) => {
  if (!boxes || boxes.length === 0) return null;

  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {boxes.map((b, idx) => (
        <div
          key={idx}
          style={{
            position: 'absolute',
            left: b.x,
            top: b.y,
            width: b.w,
            height: b.h,
            backdropFilter: `blur(${b.blurPx ?? 18}px)`,
            WebkitBackdropFilter: `blur(${b.blurPx ?? 18}px)`,
            backgroundColor: 'rgba(11, 20, 24, 0.28)',
            border: '1px solid rgba(255,255,255,0.12)',
          }}
        />
      ))}
    </AbsoluteFill>
  );
};
