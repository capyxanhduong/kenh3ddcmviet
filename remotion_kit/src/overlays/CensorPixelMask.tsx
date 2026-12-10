import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import type {Frame, Norm} from '../types';

export type CensorPixelMaskProps = {
  boxes: {x: Norm; y: Norm; w: Norm; h: Norm; start: Frame; end: Frame}[];
  pixelSize: number;
};

// Lớp này làm mờ mạnh vùng cần che (độ mờ theo pixelSize). Clip archival đã được
// pixelate thật bởi pipeline/archival_prep.py; đây là lớp bảo vệ thứ hai.
export const CensorPixelMask: React.FC<CensorPixelMaskProps> = ({boxes, pixelSize}) => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {boxes
        .filter((b) => frame >= b.start && frame < b.end)
        .map((b, i) => (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: `${b.x * 100}%`,
              top: `${b.y * 100}%`,
              width: `${b.w * 100}%`,
              height: `${b.h * 100}%`,
              backdropFilter: `blur(${pixelSize}px)`,
              backgroundColor: 'rgba(11, 20, 24, 0.35)',
            }}
          />
        ))}
    </AbsoluteFill>
  );
};
