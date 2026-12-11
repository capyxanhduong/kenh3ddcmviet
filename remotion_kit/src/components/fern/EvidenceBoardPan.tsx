// 17_25D_EVIDENCE_BOARD_PAN: một bảng nỉ đen, ảnh rách ghim đinh, băng dính, bản đồ khoanh đỏ, giấy "?",
// chỉ đỏ căng giữa các ghim. Máy ảo lia + zoom theo waypoints, không cắt cảnh.
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {BIBLE, FONTS} from '../../styles/theme';
import type {Frame, Norm, ShotProps} from '../../types';
import {CLAMP, Photo, fade, tornClip} from './paper';

export type BoardItem = {
  id: string;
  kind: 'photo' | 'map' | 'note';
  x: Norm; // tâm vật, theo kích thước bảng (0..1)
  y: Norm;
  width: number; // px trên bảng
  height: number;
  rotationDeg?: number;
  src?: string; // photo, map
  label?: string; // chữ trên băng dính
  text?: string; // giấy note, mặc định "?"
  circle?: {x: Norm; y: Norm}; // map: điểm khoanh đỏ trong tấm bản đồ, cũng là chỗ cắm ghim
};

export type Waypoint = {atFrame: Frame; x: Norm; y: Norm; zoom: number};

export type EvidenceBoardPanProps = {
  items: BoardItem[];
  links: {from: string; to: string; startFrame?: Frame}[];
  waypoints: Waypoint[]; // atFrame tăng dần; lặp lại cùng x, y, zoom để đứng đọc
  boardScale?: number; // bảng rộng gấp mấy lần khung hình
  sourceId: string;
};

const ease = Easing.bezier(0.45, 0, 0.2, 1);

export const cameraAt = (waypoints: Waypoint[], frame: number) => {
  if (!waypoints.length) return {x: 0.5, y: 0.5, zoom: 1};
  let i = 0;
  while (i < waypoints.length - 1 && frame >= waypoints[i + 1].atFrame) i++;
  const a = waypoints[i];
  const b = waypoints[Math.min(i + 1, waypoints.length - 1)];
  const t = b.atFrame > a.atFrame ? interpolate(frame, [a.atFrame, b.atFrame], [0, 1], {easing: ease, ...CLAMP}) : 0;
  return {x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, zoom: a.zoom + (b.zoom - a.zoom) * t};
};

export const EvidenceBoardPan: React.FC<ShotProps<EvidenceBoardPanProps>> = ({items, links, waypoints, boardScale = 1}) => {
  const frame = useCurrentFrame();
  const W = 1920 * boardScale;
  const H = 1080 * boardScale;
  const cam = cameraAt(waypoints, frame);
  // Không để máy nhìn ra ngoài mép bảng.
  const zoom = Math.max(cam.zoom, 1 / boardScale);
  const clamp = (v: number, half: number, size: number) => Math.min(Math.max(v, half), size - half);
  const cx = clamp(cam.x * W, 960 / zoom, W);
  const cy = clamp(cam.y * H, 540 / zoom, H);

  // Vị trí ghim trên bảng: đầu vật, riêng bản đồ có circle thì ghim vào điểm khoanh.
  const pin = (item: BoardItem) => {
    const dx = item.circle ? (item.circle.x - 0.5) * item.width : 0;
    const dy = item.circle ? (item.circle.y - 0.5) * item.height : -item.height / 2 + 22;
    const r = ((item.rotationDeg ?? 0) * Math.PI) / 180;
    return {x: item.x * W + dx * Math.cos(r) - dy * Math.sin(r), y: item.y * H + dx * Math.sin(r) + dy * Math.cos(r)};
  };

  return (
    <AbsoluteFill style={{backgroundColor: BIBLE.felt, overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: '0 0', transform: `translate(${960 - cx * zoom}px, ${540 - cy * zoom}px) scale(${zoom})`}}>
        <svg width={W} height={H} style={{position: 'absolute'}}>
          <filter id="felt">
            <feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves={2} seed={3} />
            <feColorMatrix type="matrix" values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.52  0 0 0 0.12 0" />
          </filter>
          <rect width={W} height={H} filter="url(#felt)" />
        </svg>
        {items.map((item) => (
          <div key={item.id} style={{position: 'absolute', left: item.x * W - item.width / 2, top: item.y * H - item.height / 2, width: item.width, height: item.height, transform: `rotate(${item.rotationDeg ?? 0}deg)`, filter: 'drop-shadow(0 16px 22px rgba(0,0,0,0.75))'}}>
            {item.kind === 'photo' ? (
              <>
                <div style={{position: 'absolute', inset: 0, backgroundColor: BIBLE.photoPaper, clipPath: tornClip(item.id, 1.6)}} />
                <div style={{position: 'absolute', inset: 16}}><Photo src={item.src ?? ''} /></div>
              </>
            ) : item.kind === 'map' ? (
              <div style={{position: 'absolute', inset: 0, backgroundColor: BIBLE.mapPaper, padding: 14, boxSizing: 'border-box'}}>
                {item.src ? <Img src={staticFile(item.src)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(0.7)'}} /> : null}
              </div>
            ) : (
              <div style={{position: 'absolute', inset: 0, backgroundColor: BIBLE.note, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONTS.serif, fontSize: item.height * 0.5, color: BIBLE.ink}}>{item.text ?? '?'}</div>
            )}
            {item.circle ? (
              <div style={{position: 'absolute', left: item.circle.x * item.width - 40, top: item.circle.y * item.height - 40, width: 80, height: 80, boxSizing: 'border-box', borderRadius: '50%', border: `5px solid ${BIBLE.thread}`}} />
            ) : null}
            {item.kind !== 'note' && !item.circle ? (
              // băng dính trơn dưới đinh ghim
              <div style={{position: 'absolute', left: '50%', top: -14, width: 120, height: 46, transform: 'translateX(-50%) rotate(-2deg)', backgroundColor: BIBLE.tape}} />
            ) : null}
            {item.label ? (
              <div style={{position: 'absolute', left: '50%', bottom: -18, padding: '6px 16px', transform: 'translateX(-50%) rotate(1.5deg)', backgroundColor: BIBLE.tape, whiteSpace: 'nowrap', fontFamily: FONTS.mono, fontSize: 24, color: BIBLE.ink}}>{item.label}</div>
            ) : null}
          </div>
        ))}
        <svg width={W} height={H} style={{position: 'absolute'}}>
          {links.map((link, i) => {
            const from = items.find((n) => n.id === link.from);
            const to = items.find((n) => n.id === link.to);
            if (!from || !to) return null;
            const a = pin(from);
            const b = pin(to);
            const t = link.startFrame === undefined ? 1 : fade(frame, link.startFrame, 18);
            if (t <= 0) return null;
            return (
              <line key={i} x1={a.x} y1={a.y} x2={a.x + (b.x - a.x) * t} y2={a.y + (b.y - a.y) * t} stroke={BIBLE.thread} strokeWidth={5} strokeLinecap="round" style={{filter: 'drop-shadow(0 8px 4px rgba(0,0,0,0.7))'}} />
            );
          })}
          {items.map((item) => {
            const p = pin(item);
            return (
              <g key={item.id} transform={`translate(${p.x}, ${p.y})`}>
                <circle cx={4} cy={6} r={13} fill="rgba(0,0,0,0.5)" />
                <circle r={13} fill={BIBLE.pin} />
                <circle cx={-4} cy={-4} r={4} fill={BIBLE.white} opacity={0.7} />
              </g>
            );
          })}
        </svg>
      </div>
    </AbsoluteFill>
  );
};
