import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { FONTS } from '../../styles/theme';

export interface DroneInfraredHudProps {
  coordinates: string;
  altitudeMeters: number;
  targetBox: { x: number; y: number; w: number; h: number };
  children?: React.ReactNode;
}

export const DroneInfraredHud: React.FC<DroneInfraredHudProps> = ({
  coordinates,
  altitudeMeters,
  targetBox,
  children,
}) => {
  const frame = useCurrentFrame();
  const jitterX = Math.sin(frame * 0.4) * 2.5;
  const jitterY = Math.cos(frame * 0.35) * 2.5;
  const sec = Math.floor(frame / 30);
  const ts = `00:${String(Math.floor(sec / 60)).padStart(2, '0')}:${String(sec % 60).padStart(2, '0')}:${String(frame % 30).padStart(2, '0')}`;

  return (
    <AbsoluteFill style={{ backgroundColor: '#101214', fontFamily: FONTS.mono, color: '#E2E8F0' }}>
      <AbsoluteFill style={{ filter: 'grayscale(100%) contrast(145%) brightness(92%)' }}>
        {children ?? (
          <AbsoluteFill
            style={{
              background: 'radial-gradient(circle at 52% 48%, #3B4248 0%, #15181B 65%, #090A0C 100%)',
            }}
          />
        )}
      </AbsoluteFill>

      {/* Target lock box */}
      <div
        style={{
          position: 'absolute',
          left: targetBox.x + jitterX,
          top: targetBox.y + jitterY,
          width: targetBox.w,
          height: targetBox.h,
          border: '2px solid rgba(255,255,255,0.85)',
          boxShadow: '0 0 12px rgba(255,255,255,0.35)',
        }}
      >
        <div style={{ position: 'absolute', top: -24, left: 0, fontSize: 14, letterSpacing: 1 }}>
          TGT LOCK • FLIR WHOT
        </div>
      </div>

      {/* 4-corner telemetry */}
      <div style={{ position: 'absolute', top: 32, left: 40, fontSize: 18 }}>MQ-9 REAPER • CAM 01</div>
      <div style={{ position: 'absolute', top: 32, right: 40, fontSize: 18 }}>ALT {altitudeMeters}M • {ts}</div>
      <div style={{ position: 'absolute', bottom: 32, left: 40, fontSize: 18 }}>{coordinates}</div>
      <div style={{ position: 'absolute', bottom: 32, right: 40, fontSize: 18 }}>REC ● IR-THERMAL</div>
    </AbsoluteFill>
  );
};
