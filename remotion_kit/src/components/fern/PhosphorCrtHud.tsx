import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { CameraRig } from '../../styles/CameraRig';
import { COLORS, FERN_EASING, FONTS } from '../../styles/theme';

export interface CrtItem {
  label: string;
  value: number;
  unit?: string;
}

export interface PhosphorCrtHudProps {
  mode: 'chart' | 'formula' | 'telemetry';
  title: string;
  phosphorColor?: '#39FF14' | '#FFB000';
  items?: CrtItem[];
  formulaText?: string;
}

export const PhosphorCrtHud: React.FC<PhosphorCrtHudProps> = ({
  mode,
  title,
  phosphorColor = COLORS.phosphorGreen,
  items = [],
  formulaText = '[EXPLOSIVE POWER]^1/3 ∝ [BLAST RADIUS]',
}) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [0, 32], [0, 1], {
    easing: FERN_EASING,
    extrapolateRight: 'clamp',
  });
  const maxVal = Math.max(1, ...items.map((i) => i.value));

  return (
    <CameraRig startScale={1.0} endScale={1.03}>
      <AbsoluteFill
        style={{
          backgroundColor: COLORS.crtBg,
          color: phosphorColor,
          fontFamily: FONTS.mono,
          padding: 96,
          justifyContent: 'center',
        }}
      >
        <div
          style={{
            border: `2px solid ${phosphorColor}`,
            boxShadow: `0 0 28px ${phosphorColor}33, inset 0 0 24px ${phosphorColor}22`,
            padding: '48px 56px',
            backgroundColor: 'rgba(5, 16, 8, 0.88)',
          }}
        >
          <div
            style={{
              fontSize: 32,
              fontWeight: 700,
              letterSpacing: 3,
              textTransform: 'uppercase',
              textShadow: `0 0 12px ${phosphorColor}`,
              borderBottom: `1px solid ${phosphorColor}66`,
              paddingBottom: 16,
              marginBottom: 36,
            }}
          >
            {title}
          </div>

          {mode === 'formula' ? (
            <div
              style={{
                fontSize: 48,
                fontWeight: 700,
                textAlign: 'center',
                padding: '60px 0',
                textShadow: `0 0 18px ${phosphorColor}`,
              }}
            >
              {formulaText.slice(0, Math.ceil(formulaText.length * progress))}
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 26 }}>
              {items.map((item, idx) => {
                const widthPct = (item.value / maxVal) * 100 * progress;
                const currentNum = Math.round(item.value * progress).toLocaleString('vi-VN');
                return (
                  <div key={idx}>
                    <div
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        fontSize: 24,
                        marginBottom: 8,
                      }}
                    >
                      <span>{item.label}</span>
                      <span>
                        {currentNum} {item.unit ?? ''}
                      </span>
                    </div>
                    <div style={{ width: '100%', height: 22, backgroundColor: `${phosphorColor}22` }}>
                      <div
                        style={{
                          width: `${widthPct}%`,
                          height: '100%',
                          backgroundColor: phosphorColor,
                          boxShadow: `0 0 14px ${phosphorColor}`,
                        }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* CRT Scanlines */}
        <AbsoluteFill
          style={{
            backgroundImage:
              'repeating-linear-gradient(0deg, rgba(0,0,0,0.22) 0px, rgba(0,0,0,0.22) 2px, transparent 2px, transparent 5px)',
            pointerEvents: 'none',
          }}
        />
      </AbsoluteFill>
    </CameraRig>
  );
};
