// 11_25D_TESTIMONY_QUOTE_CARD: ảnh giấy xé + nhãn tên tối bên trái, lời khai mono giữa hai gạch mảnh,
// cụm khóa nằm trên khối đỏ phát sáng.
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {CameraRig} from '../../styles/CameraRig';
import {BIBLE, FERN_EASING, FONTS} from '../../styles/theme';
import type {ShotProps} from '../../types';
import {CLAMP, Photo, fade, tornClip} from './paper';

export type TestimonyQuoteCardProps = {
  photoSrc: string;
  name: string;
  quote: string;
  highlight?: string; // cụm nằm trong quote
  attribution: string; // chức danh, hiện dưới tên
  date: string;
  recordLabel?: string; // dòng nhỏ góc phải, ví dụ "Biên bản phiên IV"
  sourceId: string;
};

export const TestimonyQuoteCard: React.FC<ShotProps<TestimonyQuoteCardProps>> = ({photoSrc, name, quote, highlight, attribution, date, recordLabel, durationInFrames}) => {
  const frame = useCurrentFrame();
  const enter = interpolate(frame, [0, 14], [0, 1], {easing: FERN_EASING, ...CLAMP});
  const lines = interpolate(frame, [6, 24], [0, 1], {easing: FERN_EASING, ...CLAMP});
  const glow = interpolate(frame, [30, 54], [0, 100], {easing: FERN_EASING, ...CLAMP});
  const at = highlight ? quote.toLowerCase().indexOf(highlight.toLowerCase()) : -1;
  const end = at < 0 ? 0 : at + (highlight as string).length;
  const rule = <div style={{height: 2, backgroundColor: BIBLE.muted, transform: `scaleX(${lines})`, transformOrigin: 'left'}} />;

  return (
    <CameraRig durationInFrames={durationInFrames}>
      <AbsoluteFill style={{background: `radial-gradient(circle at 58% 48%, ${BIBLE.quoteBg} 0%, ${BIBLE.quoteBgDeep} 80%)`}}>
        <div style={{position: 'absolute', left: 170, top: 160, width: 520, height: 720, opacity: enter, transform: `translateX(${(1 - enter) * -36}px) rotate(-1deg)`, filter: 'drop-shadow(0 18px 30px rgba(0,0,0,0.65))'}}>
          <div style={{position: 'absolute', inset: 0, backgroundColor: BIBLE.photoPaper, clipPath: tornClip(`${name}-paper`, 1.8)}} />
          <div style={{position: 'absolute', inset: 28}}><Photo src={photoSrc} /></div>
        </div>
        <div style={{position: 'absolute', left: 215, width: 430, top: 826, opacity: enter, backgroundColor: BIBLE.labelDark, clipPath: tornClip(`${name}-label`, 4), padding: '20px 18px', textAlign: 'center', fontFamily: FONTS.mono, color: BIBLE.white, textTransform: 'uppercase'}}>
          <div style={{fontSize: 34, fontWeight: 700, lineHeight: 1.3}}>{name}</div>
          <div style={{fontSize: 18, lineHeight: 1.6, color: BIBLE.muted}}>{attribution}, {date}</div>
        </div>
        <div style={{position: 'absolute', left: 790, right: 130, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', fontFamily: FONTS.mono, color: BIBLE.white}}>
          {rule}
          <div style={{fontSize: 40, lineHeight: 1.75, margin: '40px 0', textTransform: 'uppercase', opacity: fade(frame, 12, 16)}}>
            “{at < 0 ? quote : (
              <>
                {quote.slice(0, at)}
                <span style={{backgroundImage: `linear-gradient(90deg, ${BIBLE.red} ${glow}%, transparent ${glow}%)`, boxShadow: `0 0 ${glow * 0.24}px ${BIBLE.redDeep}`, boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone', padding: '2px 8px'}}>
                  {quote.slice(at, end)}
                </span>
                {quote.slice(end)}
              </>
            )}”
          </div>
          {rule}
          {recordLabel ? <div style={{marginTop: 24, textAlign: 'right', fontSize: 20, color: BIBLE.muted, textTransform: 'uppercase'}}>{recordLabel}</div> : null}
        </div>
      </AbsoluteFill>
    </CameraRig>
  );
};
