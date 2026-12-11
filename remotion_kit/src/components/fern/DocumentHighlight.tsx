// 10_25D_DOCUMENT_HIGHLIGHT: trang chữ serif trên nền tối, mép trên dưới mờ, một cụm đỏ phát sáng từng chữ.
// Chữ phải là trích dẫn thật từ nguồn (sourceId), không dùng chữ giả lấp chỗ.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {CameraRig} from '../../styles/CameraRig';
import {BIBLE, FONTS} from '../../styles/theme';
import type {Frame, ShotProps} from '../../types';
import {fade} from './paper';

export type DocumentHighlightProps = {
  before: string[]; // các đoạn phía trên cụm nhấn
  keyPhrase: string;
  after: string[];
  highlightStartFrame?: Frame;
  sourceId: string;
};

export const DocumentHighlight: React.FC<ShotProps<DocumentHighlightProps>> = ({before, keyPhrase, after, highlightStartFrame = 18, durationInFrames}) => {
  const frame = useCurrentFrame();
  const paragraph = (text: string, key: string, blur: number) => (
    <p key={key} style={{margin: '0 0 44px', filter: blur ? `blur(${blur}px)` : undefined, opacity: blur ? 0.7 : 1}}>{text}</p>
  );

  return (
    <CameraRig durationInFrames={durationInFrames}>
      <AbsoluteFill style={{backgroundColor: BIBLE.docBg, overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: 150, right: 150, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', fontFamily: FONTS.serif, fontSize: 34, lineHeight: 1.55, color: BIBLE.docText}}>
          <div style={{height: 450, display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', overflow: 'hidden'}}>
            {before.map((text, i) => paragraph(text, `b${i}`, i < before.length - 1 ? 2.5 : 0))}
          </div>
          <div style={{textAlign: 'center', textTransform: 'uppercase', fontSize: 50, lineHeight: 1.4, margin: '8px 0 52px', color: BIBLE.red, textShadow: `0 0 22px ${BIBLE.redDeep}`}}>
            {keyPhrase.split(' ').map((word, i) => (
              <span key={i} style={{opacity: 0.18 + 0.82 * fade(frame, highlightStartFrame + i * 6, 6)}}>{word} </span>
            ))}
          </div>
          <div style={{flex: 1, overflow: 'hidden'}}>
            {after.map((text, i) => paragraph(text, `a${i}`, i > 0 ? 2.5 : 0))}
          </div>
        </div>
      </AbsoluteFill>
    </CameraRig>
  );
};
