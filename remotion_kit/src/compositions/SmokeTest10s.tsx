import React from 'react';
import { AbsoluteFill, Sequence } from 'remotion';
import { ChapterSplatterCard } from '../components/fern/ChapterSplatterCard';
import { PressHighlightCard } from '../components/fern/PressHighlightCard';
import { UnitScaleGrid } from '../components/fern/UnitScaleGrid';
import { SourceCitation } from '../overlays/SourceCitation';
import { FilmGrainOverlay } from '../styles/FilmGrainOverlay';

export const SmokeTest10s: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: '#0B1418' }}>
      <Sequence from={0} durationInFrames={90}>
        <ChapterSplatterCard
          chapterNumber={1}
          title="Bóng Ma Trên Đường Biên"
          subtitle="Kiểm thử 10 giây — Font tiếng Việt & Chuyển động chuẩn fern"
          iconType="chess"
        />
      </Sequence>

      <Sequence from={90} durationInFrames={105}>
        <PressHighlightCard
          outletName="HỒ SƠ BÁO CHÍ MẪU"
          date="2026"
          headline="Hệ thống 2.5D giúp giảm 70% tải 3D trên máy 8GB VRAM"
          excerpt="Bằng cách kết hợp cảnh Mannequin Eevee ngắn với thẻ báo chí tô sáng nét cọ đỏ và lưới dữ liệu canvas, tốc độ dựng mỗi tập 15 phút được rút ngắn đáng kể."
          highlightPhrases={['tô sáng nét cọ đỏ', 'lưới dữ liệu canvas']}
          highlightStartFrame={20}
        />
        <SourceCitation label="Source: kenh3ddcmviet Smoke Test (2026)" />
      </Sequence>

      <Sequence from={195} durationInFrames={105}>
        <UnitScaleGrid
          title="QUY MÔ LƯỚI DỮ LIỆU (CANVAS 30FPS)"
          startCount={60}
          endCount={1200}
          unitValue={100}
          unitLabel="đơn vị"
          iconType="cross"
        />
      </Sequence>

      <FilmGrainOverlay opacity={0.05} />
    </AbsoluteFill>
  );
};
