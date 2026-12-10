import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {FERN_EASING} from './theme';

export type CameraRigProps = {
  children: React.ReactNode;
  durationInFrames: number;
};

export const CameraRig: React.FC<CameraRigProps> = ({children, durationInFrames}) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [1.0, 1.04], {
    easing: FERN_EASING,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${scale})`, transformOrigin: 'center center'}}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};
