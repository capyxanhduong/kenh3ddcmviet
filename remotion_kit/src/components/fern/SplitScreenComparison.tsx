// 15_25D_SPLIT_AND_POV_HUD: trái là still 3D (nón nhìn xanh nằm sẵn trong render) trên giấy xé,
// phải là ảnh hiện trường thật trong khung viền xanh phát sáng.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {CameraRig} from '../../styles/CameraRig';
import {BIBLE, FONTS} from '../../styles/theme';
import type {ShotProps} from '../../types';
import {Photo, fade, tornClip} from './paper';

export type SplitScreenComparisonProps = {
  leftSrc: string; // still 3D
  rightSrc: string; // ảnh tư liệu thật
  leftLabel?: string;
  rightLabel?: string;
  sourceId: string;
};

export const SplitScreenComparison: React.FC<ShotProps<SplitScreenComparisonProps>> = ({leftSrc, rightSrc, leftLabel, rightLabel, durationInFrames}) => {
  const frame = useCurrentFrame();
  const label = (text: string | undefined, x: number) =>
    text ? <div style={{position: 'absolute', left: x, width: 640, top: 900, textAlign: 'center', fontFamily: FONTS.sans, fontSize: 28, color: BIBLE.muted}}>{text}</div> : null;

  return (
    <CameraRig durationInFrames={durationInFrames}>
      <AbsoluteFill style={{backgroundColor: BIBLE.splitBg}}>
        <div style={{position: 'absolute', left: 185, top: 195, width: 660, height: 670, opacity: fade(frame, 0, 14)}}>
          <div style={{position: 'absolute', inset: 0, backgroundColor: BIBLE.photoPaper, clipPath: tornClip('split-left', 2)}} />
          <div style={{position: 'absolute', inset: 24}}><Photo src={leftSrc} grayscale={false} /></div>
        </div>
        <div style={{position: 'absolute', left: 1085, top: 195, width: 640, height: 640, border: `4px solid ${BIBLE.blue}`, boxShadow: `0 0 46px ${BIBLE.blue}`, opacity: fade(frame, 18, 14)}}>
          <Photo src={rightSrc} />
        </div>
        {label(leftLabel, 195)}
        {label(rightLabel, 1085)}
      </AbsoluteFill>
    </CameraRig>
  );
};
