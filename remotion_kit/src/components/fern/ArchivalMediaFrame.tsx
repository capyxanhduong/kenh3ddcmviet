// 14_25D_ARCHIVAL_MEDIA_FRAME: một ảnh tư liệu đặt nghiêng giữa mặt bàn gỗ tối, Ken Burns rất chậm.
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {BIBLE, FONTS} from '../../styles/theme';
import type {ShotProps} from '../../types';
import {CLAMP, MountedPhoto, WoodDesk, fade} from './paper';

export type ArchivalMediaFrameProps = {
  photoSrc: string;
  caption?: string; // mốc ngày tháng
  rotationDeg?: number;
  textureSrc?: string;
  sourceId: string;
};

export const ArchivalMediaFrame: React.FC<ShotProps<ArchivalMediaFrameProps>> = ({photoSrc, caption, rotationDeg = -7, textureSrc, durationInFrames}) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [1, 1.07], CLAMP);
  const enter = fade(frame, 0, 14);

  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${scale})`}}>
        <WoodDesk textureSrc={textureSrc}>
          <div style={{position: 'absolute', left: 750, top: 260, opacity: enter, transform: `rotate(${rotationDeg}deg)`}}>
            <MountedPhoto src={photoSrc} width={420} height={560} />
          </div>
          {caption ? <div style={{position: 'absolute', left: 0, right: 0, top: 905, textAlign: 'center', fontFamily: FONTS.serif, fontSize: 36, color: BIBLE.white, opacity: fade(frame, 18, 14)}}>{caption}</div> : null}
        </WoodDesk>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
