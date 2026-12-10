import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ForeignQuoteBubble} from '../../overlays/ForeignQuoteBubble';
import {CameraRig} from '../../styles/CameraRig';
import {FONTS} from '../../styles/theme';
import type {Frame, Norm, ShotProps} from '../../types';

export type PolaroidDeskSceneProps = {
  photos: {src: string; caption: string; x: Norm; y: Norm; rotationDeg: number; dropAtFrame: Frame; sourceId: string}[];
  stamps?: {text: string; photoIndex: number; atFrame: Frame}[];
  radioSubtitle?: {original: string; translation: string; startFrame: Frame; endFrame: Frame; language: string};
};

export const PolaroidDeskScene: React.FC<ShotProps<PolaroidDeskSceneProps>> = ({photos, stamps = [], radioSubtitle, durationInFrames}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  // rung khung ±4 px trong 3 frame ngay sau khi dấu chạm bàn
  const shaking = stamps.some((s) => frame >= s.atFrame + 6 && frame < s.atFrame + 9);
  const shake = shaking ? (frame % 2 === 0 ? 4 : -4) : 0;

  return (
    <AbsoluteFill>
      <CameraRig durationInFrames={durationInFrames}>
        <AbsoluteFill
          style={{
            backgroundColor: '#2A1E16',
            backgroundImage:
              'repeating-linear-gradient(92deg, rgba(255,255,255,0.025) 0px, rgba(0,0,0,0.12) 7px, transparent 15px), radial-gradient(circle at 50% 45%, rgba(255,210,160,0.12), rgba(0,0,0,0.6) 85%)',
            transform: `translate(${shake}px, ${-shake}px)`,
          }}
        >
          {photos.map((photo, i) => {
            if (frame < photo.dropAtFrame) return null;
            const drop = spring({frame: frame - photo.dropAtFrame, fps, config: {damping: 14}});
            return (
              <div key={i} style={{position: 'absolute', left: photo.x * 1920 - 190, top: photo.y * 1080 - 220, width: 380, boxSizing: 'border-box', backgroundColor: '#F3EFE4', padding: '18px 18px 24px', boxShadow: `0 ${60 - 40 * drop}px ${90 - 55 * drop}px rgba(0,0,0,0.65)`, transform: `scale(${1.25 - 0.25 * drop}) rotate(${photo.rotationDeg}deg)`}}>
                <div style={{width: 344, height: 310, backgroundColor: '#3F3F46', overflow: 'hidden'}}>
                  {photo.src ? <Img src={staticFile(photo.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : null}
                </div>
                <div style={{marginTop: 16, fontFamily: FONTS.serif, fontSize: 22, color: '#1F1F1F', textAlign: 'center'}}>{photo.caption}</div>
              </div>
            );
          })}
          {stamps.map((stamp, i) => {
            const photo = photos[stamp.photoIndex];
            if (!photo || frame < stamp.atFrame) return null;
            const scale = interpolate(frame, [stamp.atFrame, stamp.atFrame + 6], [1.6, 1], {extrapolateRight: 'clamp'});
            return (
              <div key={i} style={{position: 'absolute', left: photo.x * 1920, top: photo.y * 1080, transform: `translate(-50%, -50%) rotate(-11deg) scale(${scale})`, fontFamily: FONTS.display, fontSize: 54, fontWeight: 800, whiteSpace: 'nowrap', color: 'rgba(185, 28, 28, 0.9)', border: '7px solid rgba(185, 28, 28, 0.9)', padding: '8px 28px'}}>
                {stamp.text}
              </div>
            );
          })}
        </AbsoluteFill>
      </CameraRig>
      {radioSubtitle ? <ForeignQuoteBubble {...radioSubtitle} speaker="Radio" style="typewriter" /> : null}
    </AbsoluteFill>
  );
};
