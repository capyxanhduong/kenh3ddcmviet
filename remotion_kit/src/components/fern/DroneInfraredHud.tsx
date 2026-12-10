import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {CameraRig} from '../../styles/CameraRig';
import {FONTS} from '../../styles/theme';
import type {Frame, Norm, ShotProps} from '../../types';

export type DroneInfraredHudProps = {
  platformLabel: string;
  footageSrc: string; // video hoặc ảnh trong thư mục tập; rỗng thì vẽ nền
  timecode: string; // "HH:MM:SS:FF" tại frame đầu shot
  targets: {x: Norm; y: Norm; w: Norm; h: Norm; label: string; lockAtFrame: Frame}[];
  sourceId: string;
};

const pad = (n: number) => String(n).padStart(2, '0');

const advance = (timecode: string, frames: number) => {
  const [h = 0, m = 0, s = 0, f = 0] = timecode.split(':').map(Number);
  const total = (h * 3600 + m * 60 + s) * 30 + f + frames;
  const sec = Math.floor(total / 30);
  return `${pad(Math.floor(sec / 3600))}:${pad(Math.floor(sec / 60) % 60)}:${pad(sec % 60)}:${pad(total % 30)}`;
};

export const DroneInfraredHud: React.FC<ShotProps<DroneInfraredHudProps>> = ({platformLabel, footageSrc, timecode, targets, shotId, durationInFrames}) => {
  const frame = useCurrentFrame();
  const jitterX = random(`${shotId}-x-${frame}`) * 2 - 1;
  const jitterY = random(`${shotId}-y-${frame}`) * 2 - 1;
  const media: React.CSSProperties = {width: '100%', height: '100%', objectFit: 'cover'};
  const isVideo = /\.(mp4|mov|webm)$/i.test(footageSrc);

  return (
    <CameraRig durationInFrames={durationInFrames}>
      <AbsoluteFill style={{backgroundColor: '#101214', fontFamily: FONTS.mono, color: '#E2E8F0'}}>
        <AbsoluteFill style={{filter: 'grayscale(1) invert(1) contrast(1.35) brightness(0.8)', transform: `translate(${jitterX}px, ${jitterY}px)`}}>
          {!footageSrc ? (
            <AbsoluteFill style={{background: 'radial-gradient(circle at 52% 48%, #C4BDB7 0%, #EAE7E4 65%, #F6F5F3 100%)'}} />
          ) : isVideo ? (
            <OffthreadVideo src={staticFile(footageSrc)} muted style={media} />
          ) : (
            <Img src={staticFile(footageSrc)} style={media} />
          )}
        </AbsoluteFill>
        {targets.map((target) => {
          if (frame < target.lockAtFrame - 12) return null;
          const shrink = interpolate(frame, [target.lockAtFrame - 12, target.lockAtFrame], [1.8, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
          const visible = frame < target.lockAtFrame || Math.floor((frame - target.lockAtFrame) / 7.5) % 2 === 0; // 2 Hz
          return (
            <div key={target.label} style={{position: 'absolute', left: `${target.x * 100}%`, top: `${target.y * 100}%`, width: `${target.w * 100}%`, height: `${target.h * 100}%`, transform: `scale(${shrink})`, border: `2px solid rgba(255,255,255,${visible ? 0.9 : 0.25})`}}>
              <div style={{position: 'absolute', top: -26, left: 0, fontSize: 18, whiteSpace: 'nowrap'}}>{target.label}</div>
            </div>
          );
        })}
        <div style={{position: 'absolute', top: 48, left: 48, fontSize: 22}}>{platformLabel}</div>
        <div style={{position: 'absolute', bottom: 80, right: 80, fontSize: 22}}>REC ● {advance(timecode, frame)}</div>
      </AbsoluteFill>
    </CameraRig>
  );
};
