// 12_25D_RELATIONSHIP_BOARD: đúng hai nhân vật, ảnh góc album, đường đỏ gặp nhau ở vòng tròn giữa.
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {CameraRig} from '../../styles/CameraRig';
import {BIBLE, FERN_EASING, FONTS} from '../../styles/theme';
import type {ShotProps} from '../../types';
import {CLAMP, MountedPhoto, fade} from './paper';

type Person = {photoSrc: string; name: string; role: string};

export type RelationshipBoardProps = {
  left: Person;
  right: Person;
  linkLabel: string; // ngắn, ví dụ năm "1974"
  sourceId: string;
};

export const RelationshipBoard: React.FC<ShotProps<RelationshipBoardProps>> = ({left, right, linkLabel, durationInFrames}) => {
  const frame = useCurrentFrame();
  const line = interpolate(frame, [24, 48], [0, 1], {easing: FERN_EASING, ...CLAMP});

  const card = (person: Person, x: number, start: number) => {
    const enter = fade(frame, start, 14);
    return (
      <div style={{position: 'absolute', left: x - 235, top: 230, width: 470, textAlign: 'center', opacity: enter, transform: `translateY(${(1 - enter) * 26}px)`}}>
        <div style={{display: 'inline-block'}}><MountedPhoto src={person.photoSrc} width={430} height={590} corners /></div>
        <div style={{marginTop: 40, fontFamily: FONTS.serif, fontSize: 44, color: BIBLE.white}}>{person.name}</div>
        <div style={{marginTop: 10, fontFamily: FONTS.sans, fontSize: 22, color: BIBLE.muted, textTransform: 'uppercase'}}>{person.role}</div>
      </div>
    );
  };

  return (
    <CameraRig durationInFrames={durationInFrames}>
      <AbsoluteFill style={{background: `radial-gradient(circle at 50% 48%, ${BIBLE.boardGlow} 0%, ${BIBLE.boardBg} 48%)`}}>
        {card(left, 428, 0)}
        {card(right, 1492, 10)}
        <svg width={1920} height={1080} style={{position: 'absolute'}}>
          {[[643, 872], [1277, 1048]].map(([from, to]) => (
            <g key={from} opacity={line > 0 ? 0.9 : 0}>
              <line x1={from} y1={540} x2={from + (to - from) * line} y2={540} stroke={BIBLE.thread} strokeWidth={3} />
              <circle cx={to} cy={540} r={7} fill={BIBLE.thread} opacity={fade(frame, 46, 4)} />
            </g>
          ))}
          <g opacity={fade(frame, 44, 10)}>
            <circle cx={960} cy={540} r={58} fill="none" stroke={BIBLE.thread} strokeWidth={3} />
            <text x={960} y={552} textAnchor="middle" fill={BIBLE.white} fontFamily={FONTS.sans} fontSize={32}>{linkLabel}</text>
          </g>
        </svg>
      </AbsoluteFill>
    </CameraRig>
  );
};
