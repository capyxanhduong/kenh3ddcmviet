// Ba chuyển cảnh che khung đặt chồng lên điểm cắt. Thông số khóa: core/CAMERA_AND_TRANSITION_BIBLE.md mục 4.
// MATCH_MOTION và HARD_CUT là cắt cứng 0 frame nên không có overlay.
import React from 'react';
import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame} from 'remotion';
import type {TransitionOut} from '../types';

type Spec = {
  frames: number;
  lead: number; // số frame overlay bắt đầu trước điểm cắt
  sfx: {file: string; gainDb: number; skipFrames?: number}; // skipFrames: đoạn im lặng ở đầu file
};

export const TRANSITIONS: Record<Exclude<TransitionOut, 'MATCH_MOTION' | 'HARD_CUT'>, Spec> = {
  BLACK_BEAT: {frames: 12, lead: 6, sfx: {file: 'sfx_low_thud.mp3', gainDb: -6, skipFrames: 62}},
  FOG_WIPE: {frames: 14, lead: 7, sfx: {file: 'sfx_whoosh_soft.mp3', gainDb: -8}},
  FLASH_STING: {frames: 4, lead: 2, sfx: {file: 'sfx_projector_click.mp3', gainDb: -16}},
};

// FLASH_STING bản đỏ đổi cả màu lẫn tiếng.
const RED_STING = {file: 'sfx_whoosh_deep.mp3', gainDb: -12};

export const transitionSfx = (kind: TransitionOut, variant?: 'red'): Spec['sfx'] | null => {
  if (kind === 'MATCH_MOTION' || kind === 'HARD_CUT') return null;
  return kind === 'FLASH_STING' && variant === 'red' ? RED_STING : TRANSITIONS[kind].sfx;
};

const CLAMP = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const Picture: React.FC<{kind: TransitionOut; variant?: 'red'}> = ({kind, variant}) => {
  const frame = useCurrentFrame();

  if (kind === 'BLACK_BEAT') {
    // fade-in 3f, giữ 6f, fade-out 3f
    return <AbsoluteFill style={{backgroundColor: '#080C0E', opacity: interpolate(frame, [0, 3, 9, 12], [0, 1, 1, 0], CLAMP)}} />;
  }
  if (kind === 'FOG_WIPE') {
    // Làn khói rộng 220% lướt từ phải sang; frame 6–8 phần đặc phủ kín khung.
    const left = interpolate(frame, [0, 6, 8, 14], [100, -55, -65, -220], CLAMP);
    return (
      <AbsoluteFill style={{overflow: 'hidden', opacity: interpolate(frame, [0, 6, 8, 14], [0, 0.98, 0.98, 0], CLAMP)}}>
        <div
          style={{
            position: 'absolute',
            top: 0,
            bottom: 0,
            left: `${left}%`,
            width: '220%',
            background: 'linear-gradient(90deg, transparent 0%, #0D171C 18%, #1B2D36 40%, #0D171C 55%, #1B2D36 70%, #0D171C 82%, transparent 100%)',
          }}
        />
      </AbsoluteFill>
    );
  }
  if (kind === 'FLASH_STING') {
    return (
      <AbsoluteFill
        style={{backgroundColor: variant === 'red' ? '#FF2A2A' : '#FFF6EB', opacity: interpolate(frame, [0, 2, 4], [0, 0.85, 0], CLAMP)}}
      />
    );
  }
  return null;
};

/** cutFrame: frame đầu tiên của shot sau. playSfx=false khi thiếu file (bản nháp). */
export const TransitionOverlay: React.FC<{kind: TransitionOut; variant?: 'red'; cutFrame: number; playSfx: boolean}> = ({
  kind,
  variant,
  cutFrame,
  playSfx,
}) => {
  if (kind === 'MATCH_MOTION' || kind === 'HARD_CUT') return null;
  const {frames, lead} = TRANSITIONS[kind];
  const sfx = transitionSfx(kind, variant);
  const from = Math.max(0, cutFrame - lead);

  return (
    <>
      <Sequence name={kind} from={from} durationInFrames={frames}>
        <Picture kind={kind} variant={variant} />
      </Sequence>
      {playSfx && sfx ? (
        // Tiếng dài hơn hình nên nằm trong Sequence riêng, không bị cắt cụt.
        <Sequence name={`${kind}-sfx`} from={from}>
          <Audio src={staticFile(`audio_kit/sfx/${sfx.file}`)} startFrom={sfx.skipFrames ?? 0} volume={10 ** (sfx.gainDb / 20)} />
        </Sequence>
      ) : null}
    </>
  );
};
