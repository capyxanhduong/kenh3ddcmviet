import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';

export interface CameraRigProps {
  children: React.ReactNode;
  startScale?: number;
  endScale?: number;
  panX?: number;
  panY?: number;
}

export const CameraRig: React.FC<CameraRigProps> = ({
  children,
  startScale = 1.0,
  endScale = 1.04,
  panX = 0,
  panY = 0,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const scale = interpolate(frame, [0, Math.max(1, durationInFrames)], [startScale, endScale], {
    extrapolateRight: 'clamp',
  });
  const tx = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, panX], {
    extrapolateRight: 'clamp',
  });
  const ty = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, panY], {
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <AbsoluteFill
        style={{
          transform: `translate3d(${tx}px, ${ty}px, 0) scale(${scale})`,
          transformOrigin: 'center center',
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
