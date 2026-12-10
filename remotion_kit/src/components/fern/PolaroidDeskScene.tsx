import React from 'react';
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { CameraRig } from '../../styles/CameraRig';
import { COLORS, FONTS } from '../../styles/theme';

export interface PolaroidPhoto {
  caption: string;
  rotation: number;
  src?: string;
}

export interface PolaroidDeskSceneProps {
  photos: PolaroidPhoto[];
  stampText?: string;
  stampFrame?: number;
}

export const PolaroidDeskScene: React.FC<PolaroidDeskSceneProps> = ({
  photos,
  stampText,
  stampFrame = 30,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const stampActive = Boolean(stampText) && frame >= stampFrame;
  const stampScale = stampActive
    ? spring({ frame: frame - stampFrame, fps, from: 2.2, to: 1.0, config: { damping: 12, stiffness: 220 } })
    : 0;

  const isShaking = stampActive && frame - stampFrame < 4;
  const shakeX = isShaking ? ((frame % 2 === 0 ? 1 : -1) * 3) : 0;
  const shakeY = isShaking ? ((frame % 2 === 0 ? -1 : 1) * 3) : 0;

  return (
    <CameraRig startScale={1.0} endScale={1.04}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 45%, #342318 0%, ${COLORS.woodDark} 70%, #0E0907 100%)`,
          justifyContent: 'center',
          alignItems: 'center',
          transform: `translate(${shakeX}px, ${shakeY}px)`,
        }}
      >
        <div style={{ display: 'flex', gap: 44, alignItems: 'center' }}>
          {photos.map((photo, idx) => {
            const drop = spring({
              frame: Math.max(0, frame - idx * 8),
              fps,
              from: -80,
              to: 0,
              config: { damping: 14 },
            });
            return (
              <div
                key={idx}
                style={{
                  width: 380,
                  backgroundColor: '#F3EFE4',
                  padding: '18px 18px 46px 18px',
                  boxShadow: '0 24px 48px rgba(0,0,0,0.7)',
                  transform: `translateY(${drop}px) rotate(${photo.rotation}deg)`,
                }}
              >
                <div
                  style={{
                    width: '100%',
                    height: 310,
                    backgroundColor: '#27272A',
                    backgroundImage: photo.src ? `url(${photo.src})` : undefined,
                    backgroundSize: 'cover',
                    backgroundPosition: 'center',
                  }}
                />
                <div
                  style={{
                    marginTop: 18,
                    fontFamily: FONTS.serif,
                    fontSize: 20,
                    color: '#1F1F1F',
                    textAlign: 'center',
                  }}
                >
                  {photo.caption}
                </div>
              </div>
            );
          })}
        </div>

        {stampActive && stampText ? (
          <div
            style={{
              position: 'absolute',
              fontFamily: FONTS.display,
              fontSize: 82,
              fontWeight: 800,
              color: 'rgba(185, 28, 28, 0.88)',
              border: '8px solid rgba(185, 28, 28, 0.88)',
              padding: '12px 38px',
              letterSpacing: 6,
              textTransform: 'uppercase',
              transform: `rotate(-11deg) scale(${stampScale})`,
            }}
          >
            {stampText}
          </div>
        ) : null}
      </AbsoluteFill>
    </CameraRig>
  );
};
