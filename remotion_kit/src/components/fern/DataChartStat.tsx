// 13_25D_DATA_CHART_STAT: biểu đồ 2D phẳng, không lưới. Một đường đỏ chạy từ trái sang phải.
// Đường cong đơn điệu từng đoạn (không vọt quá số liệu thật).
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {BIBLE, FERN_EASING, FONTS} from '../../styles/theme';
import type {ShotProps} from '../../types';
import {CLAMP, fade} from './paper';

export type DataChartStatProps = {
  points: {x: number; y: number}[]; // ít nhất 2 điểm, x tăng dần, số liệu có nguồn
  markers?: number[]; // giá trị x cần chấm tròn
  xTicks?: number[];
  yMax?: number;
  unit?: string;
  sourceId: string;
};

const L = 160;
const R = 1780;
const T = 110;
const B = 940;

// Fritsch–Carlson: Bezier đơn điệu giữa hai điểm liên tiếp.
const monotonePath = (p: {x: number; y: number}[]) => {
  const slope = p.slice(1).map((q, i) => (q.y - p[i].y) / (q.x - p[i].x));
  const tangent = p.map((_, i) => {
    if (i === 0) return slope[0];
    if (i === p.length - 1) return slope[i - 1];
    const a = slope[i - 1];
    const b = slope[i];
    return a * b <= 0 ? 0 : (2 * a * b) / (a + b);
  });
  return p.slice(1).reduce((d, q, i) => {
    const h = (q.x - p[i].x) / 3;
    return `${d} C ${p[i].x + h} ${p[i].y + tangent[i] * h} ${q.x - h} ${q.y - tangent[i + 1] * h} ${q.x} ${q.y}`;
  }, `M ${p[0].x} ${p[0].y}`);
};

export const DataChartStat: React.FC<ShotProps<DataChartStatProps>> = ({points, markers = [], xTicks, yMax, unit}) => {
  const frame = useCurrentFrame();
  if (points.length < 2) throw new Error('DataChartStat cần ít nhất 2 điểm số liệu');
  const x0 = points[0].x;
  const x1 = points[points.length - 1].x;
  const top = yMax ?? Math.max(...points.map((p) => p.y)) * 1.1;
  const sx = (x: number) => L + ((x - x0) / (x1 - x0)) * (R - L);
  const sy = (y: number) => B - (y / top) * (B - T);
  const path = monotonePath(points.map((p) => ({x: sx(p.x), y: sy(p.y)})));
  const draw = interpolate(frame, [10, 70], [0, 1], {easing: FERN_EASING, ...CLAMP});
  const reveal = L + (R - L) * draw;
  const label = {fill: BIBLE.chartAxis, fontFamily: FONTS.sans, fontSize: 22};

  return (
    <AbsoluteFill style={{backgroundColor: BIBLE.chartBg}}>
      <svg width={1920} height={1080}>
        <defs>
          <linearGradient id="stat-area" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={BIBLE.red} stopOpacity="0.55" />
            <stop offset="1" stopColor={BIBLE.red} stopOpacity="0.04" />
          </linearGradient>
          <clipPath id="stat-reveal"><rect x={0} y={0} width={reveal + 1} height={1080} /></clipPath>
        </defs>
        <path d={`M ${L} ${T} V ${B} H ${R + 20}`} fill="none" stroke={BIBLE.chartAxis} strokeWidth={2} />
        {[0, 0.25, 0.5, 0.75, 1].map((f) => (
          <text key={f} x={L - 20} y={sy(top * f) + 8} textAnchor="end" {...label}>{Math.round(top * f).toLocaleString('vi-VN')}</text>
        ))}
        {(xTicks ?? points.map((p) => p.x)).map((x) => (
          <text key={x} x={sx(x)} y={B + 42} textAnchor="middle" {...label}>{x}</text>
        ))}
        {unit ? <text x={L} y={T - 34} {...label}>{unit}</text> : null}
        <g clipPath="url(#stat-reveal)">
          <path d={`${path} L ${R} ${B} L ${L} ${B} Z`} fill="url(#stat-area)" />
          <path d={path} fill="none" stroke={BIBLE.red} strokeWidth={5} style={{filter: `drop-shadow(0 0 10px ${BIBLE.red})`}} />
        </g>
        {points.filter((p) => markers.includes(p.x)).map((p) => (
          <g key={p.x} transform={`translate(${sx(p.x)}, ${sy(p.y)})`} opacity={reveal >= sx(p.x) - 1 ? 1 : 0}>
            <circle r={13} fill="none" stroke={BIBLE.white} strokeWidth={2.5} />
            <circle r={6} fill={BIBLE.white} />
            <text x={-22} y={-18} textAnchor="end" {...label} fontSize={34} opacity={fade(frame, 20, 10)}>{p.y.toLocaleString('vi-VN')}</text>
          </g>
        ))}
      </svg>
    </AbsoluteFill>
  );
};
