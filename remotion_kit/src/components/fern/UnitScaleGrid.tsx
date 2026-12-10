import React, { useEffect, useRef } from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { COLORS, FERN_EASING, FONTS } from '../../styles/theme';

export interface UnitScaleGridProps {
  title: string;
  startCount: number;
  endCount: number;
  unitValue?: number;
  unitLabel: string;
  iconType?: 'dot' | 'cross';
  accentColor?: string;
}

export const UnitScaleGrid: React.FC<UnitScaleGridProps> = ({
  title,
  startCount,
  endCount,
  unitValue = 1,
  unitLabel,
  iconType = 'dot',
  accentColor = COLORS.accentRed,
}) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const visibleUnits = Math.max(
    1,
    Math.round(
      interpolate(frame, [10, Math.max(20, durationInFrames - 15)], [startCount, endCount], {
        easing: FERN_EASING,
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      })
    )
  );

  // Vẽ trực tiếp bằng <canvas> để không crash 16GB RAM kể cả khi render hàng chục nghìn phần tử
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const W = canvas.width;
    const H = canvas.height;
    ctx.clearRect(0, 0, W, H);

    const drawCount = Math.min(visibleUnits, 12000);
    const cols = Math.ceil(Math.sqrt(drawCount * (W / H)));
    const rows = Math.ceil(drawCount / cols);
    const cellW = W / cols;
    const cellH = H / rows;
    const size = Math.max(1.5, Math.min(cellW, cellH) * 0.36);

    ctx.fillStyle = accentColor;
    ctx.strokeStyle = accentColor;
    ctx.lineWidth = Math.max(1, size * 0.35);

    for (let i = 0; i < drawCount; i++) {
      const c = i % cols;
      const r = Math.floor(i / cols);
      const cx = (c + 0.5) * cellW;
      const cy = (r + 0.5) * cellH;

      if (iconType === 'dot') {
        ctx.beginPath();
        ctx.arc(cx, cy, size, 0, Math.PI * 2);
        ctx.fill();
      } else {
        ctx.beginPath();
        ctx.moveTo(cx, cy - size);
        ctx.lineTo(cx, cy + size);
        ctx.moveTo(cx - size * 0.7, cy - size * 0.25);
        ctx.lineTo(cx + size * 0.7, cy - size * 0.25);
        ctx.stroke();
      }
    }
  }, [visibleUnits, iconType, accentColor]);

  const totalReal = (visibleUnits * unitValue).toLocaleString('vi-VN');

  return (
    <AbsoluteFill style={{ backgroundColor: COLORS.collageBg, padding: '64px 80px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 24 }}>
        <div style={{ fontFamily: FONTS.display, fontSize: 40, fontWeight: 800, color: COLORS.textPrimary }}>
          {title}
        </div>
        <div style={{ fontFamily: FONTS.mono, fontSize: 38, fontWeight: 700, color: accentColor }}>
          {totalReal} {unitLabel}
        </div>
      </div>

      <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <canvas ref={canvasRef} width={1760} height={820} style={{ width: 1760, height: 820 }} />
      </div>
    </AbsoluteFill>
  );
};
