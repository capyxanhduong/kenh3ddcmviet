import React, {useLayoutEffect, useRef} from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {CameraRig} from '../../styles/CameraRig';
import {COLORS, FERN_EASING, FONTS} from '../../styles/theme';
import type {Frame, ShotProps} from '../../types';

export type UnitScaleGridProps = {
  unitValue: number;
  symbol: 'cross' | 'dot';
  fromTotal: number;
  toTotal: number;
  legend: string;
  zoomStartFrame: Frame;
  zoomEndFrame: Frame;
  sourceId: string;
};

const MAX_SYMBOLS = 20000;
const W = 1760;
const H = 820;

export const UnitScaleGrid: React.FC<ShotProps<UnitScaleGridProps>> = ({
  unitValue,
  symbol,
  fromTotal,
  toTotal,
  legend,
  zoomStartFrame,
  zoomEndFrame,
  durationInFrames,
}) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const frame = useCurrentFrame();
  const t = interpolate(frame, [zoomStartFrame, Math.max(zoomStartFrame + 1, zoomEndFrame)], [0, 1], {easing: FERN_EASING, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  // nội suy theo thang log
  const total = Math.exp(Math.log(Math.max(1, fromTotal)) * (1 - t) + Math.log(Math.max(1, toTotal)) * t);
  const count = Math.max(1, Math.round(total / unitValue));
  const group = Math.ceil(count / MAX_SYMBOLS);
  const drawn = Math.ceil(count / group);

  useLayoutEffect(() => {
    const ctx = canvasRef.current?.getContext('2d');
    if (!ctx) return;
    ctx.clearRect(0, 0, W, H);
    const cols = Math.ceil(Math.sqrt(drawn * (W / H)));
    const rows = Math.ceil(drawn / cols);
    const cell = Math.max(1, Math.floor(Math.min(W / cols, H / rows)));
    const size = Math.max(1, cell * 0.36);
    const left = (W - cols * cell) / 2;
    const top = (H - rows * cell) / 2;
    ctx.fillStyle = COLORS.accentRed;
    ctx.strokeStyle = COLORS.accentRed;
    ctx.lineWidth = Math.max(1, size * 0.35);
    ctx.beginPath();
    for (let i = 0; i < drawn; i++) {
      const x = left + ((i % cols) + 0.5) * cell;
      const y = top + (Math.floor(i / cols) + 0.5) * cell;
      if (symbol === 'dot') {
        ctx.moveTo(x + size, y);
        ctx.arc(x, y, size, 0, Math.PI * 2);
      } else {
        ctx.moveTo(x, y - size);
        ctx.lineTo(x, y + size);
        ctx.moveTo(x - size * 0.7, y - size * 0.25);
        ctx.lineTo(x + size * 0.7, y - size * 0.25);
      }
    }
    if (symbol === 'dot') ctx.fill();
    else ctx.stroke();
  }, [drawn, symbol]);

  return (
    <CameraRig durationInFrames={durationInFrames}>
      <AbsoluteFill style={{backgroundColor: COLORS.crtBg, padding: '90px 80px'}}>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
          <div style={{fontFamily: FONTS.mono, fontSize: 32, color: COLORS.textPrimary}}>
            {legend}
            {group > 1 ? ` (mỗi ô vẽ ${group} ký hiệu)` : ''}
          </div>
          <div style={{fontFamily: FONTS.mono, fontSize: 64, fontWeight: 700, color: COLORS.accentRed}}>
            {Math.round(total).toLocaleString('vi-VN')}
          </div>
        </div>
        <div style={{flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <canvas ref={canvasRef} width={W} height={H} style={{width: W, height: H}} />
        </div>
      </AbsoluteFill>
    </CameraRig>
  );
};
