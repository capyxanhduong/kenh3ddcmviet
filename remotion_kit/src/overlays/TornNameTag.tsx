// Nhãn tên kiểu LEMMiNO: nền đen #111111, viền giấy xé trắng, mũi nhọn trỏ xuống đầu nhân vật sa bàn.
// Tham chiếu: research/ref_frames/lemmino_keyframes/10_lee_oswald_walking.jpg
import React from 'react';
import {random, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {FONTS} from '../styles/theme';
import type {NameTag} from '../types';

const BORDER = 9;
const POINTER = 18;

/** Đa giác chữ nhật mép răng cưa, lặp lại được nhờ random(seed). */
const torn = (x: number, y: number, w: number, h: number, jitter: number, seed: string) => {
  const points: string[] = [];
  const edge = (ax: number, ay: number, bx: number, by: number, nx: number, ny: number, side: string) => {
    const steps = Math.max(2, Math.round(Math.hypot(bx - ax, by - ay) / 7));
    for (let i = 0; i < steps; i++) {
      const t = i / steps;
      const off = (random(`${seed}-${side}-${i}`) - 0.5) * 2 * jitter;
      points.push(`${ax + (bx - ax) * t + nx * off},${ay + (by - ay) * t + ny * off}`);
    }
  };
  edge(x, y, x + w, y, 0, 1, 't');
  edge(x + w, y, x + w, y + h, 1, 0, 'r');
  edge(x + w, y + h, x, y + h, 0, 1, 'b');
  edge(x, y + h, x, y, 1, 0, 'l');
  return points.join(' ');
};

/** Hình nhãn, chưa định vị. JetBrains Mono rộng đúng 0.6em mỗi ký tự nên tính được bề rộng. */
export const TornLabel: React.FC<{label: string; fontSize?: number; pointer?: boolean}> = ({label, fontSize = 30, pointer = true}) => {
  const textWidth = [...label.normalize('NFC')].length * fontSize * 0.6;
  const width = textWidth + 36 + BORDER * 2;
  const height = fontSize + 18 + BORDER * 2;
  const total = height + (pointer ? POINTER : 0);
  const mid = width / 2;

  return (
    <svg width={width + 8} height={total + 8} viewBox={`-4 -4 ${width + 8} ${total + 8}`} style={{display: 'block', filter: 'drop-shadow(0 4px 10px rgba(0,0,0,0.45))'}}>
      {pointer ? <polygon points={`${mid - 17},${height - 3} ${mid + 17},${height - 3} ${mid},${total}`} fill="#F4F2EC" /> : null}
      <polygon points={torn(0, 0, width, height, 2.6, `${label}-paper`)} fill="#F4F2EC" />
      <polygon points={torn(BORDER, BORDER, width - BORDER * 2, height - BORDER * 2, 1.8, `${label}-ink`)} fill="#111111" />
      <text x={mid} y={height / 2} dominantBaseline="central" textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.mono} fontSize={fontSize} fontWeight={700}>
        {label}
      </text>
    </svg>
  );
};

/** x, y (0–1) là vị trí đầu mũi nhọn, tức ngay trên đầu nhân vật. */
export const TornNameTag: React.FC<NameTag> = ({label, x, y, appearAtFrame = 0}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  if (frame < appearAtFrame) return null;
  const pop = spring({frame: frame - appearAtFrame, fps, config: {damping: 14}});

  return (
    <div style={{position: 'absolute', left: x * width, top: y * height, transform: `translate(-50%, -100%) scale(${pop})`, transformOrigin: 'bottom center', pointerEvents: 'none'}}>
      <TornLabel label={label} />
    </div>
  );
};
