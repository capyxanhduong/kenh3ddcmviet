import React from 'react';
import {AbsoluteFill, Sequence} from 'remotion';
import {ChapterSplatterCard} from '../components/fern/ChapterSplatterCard';
import {PressHighlightCard} from '../components/fern/PressHighlightCard';
import {UnitScaleGrid} from '../components/fern/UnitScaleGrid';
import {SourceCitation} from '../overlays/SourceCitation';
import {FilmGrainOverlay} from '../styles/FilmGrainOverlay';

export const SmokeTest10s: React.FC = () => {
  return (
    <AbsoluteFill style={{backgroundColor: '#0B1418'}}>
      <Sequence from={0} durationInFrames={90}>
        <ChapterSplatterCard
          shotId="smoke1"
          skin="investigation"
          durationInFrames={90}
          chapterNumber={1}
          title="Bóng Ma Trên Đường Biên"
          items={[
            {label: 'Kiểm thử font tiếng Việt', icon: 'chess'},
            {label: 'Chuyển động chuẩn fern', icon: 'flask'},
          ]}
          activeIndex={0}
        />
      </Sequence>

      <Sequence from={90} durationInFrames={105}>
        <PressHighlightCard
          shotId="smoke2"
          skin="investigation"
          durationInFrames={105}
          outlet="Hồ sơ báo chí mẫu"
          date="2026-01-15"
          headline="Hệ thống 2.5D giúp giảm tải 3D trên máy 8GB VRAM"
          excerpt="Nội dung mẫu để kiểm tra thẻ báo chí tô sáng nét cọ đỏ và lưới dữ liệu canvas."
          highlights={['tô sáng nét cọ đỏ', 'lưới dữ liệu canvas']}
          sourceId="smoke"
        />
        <SourceCitation text="Nguồn: kenh3ddcmviet Smoke Test (mẫu)" startFrame={0} endFrame={105} />
      </Sequence>

      <Sequence from={195} durationInFrames={105}>
        <UnitScaleGrid
          shotId="smoke3"
          skin="science_history"
          durationInFrames={105}
          unitValue={100}
          symbol="cross"
          fromTotal={6600}
          toTotal={660000}
          legend="† = 100 đơn vị (dữ liệu mẫu)"
          zoomStartFrame={15}
          zoomEndFrame={85}
          sourceId="smoke"
        />
      </Sequence>

      <FilmGrainOverlay opacity={0.05} seed="smoke" />
    </AbsoluteFill>
  );
};
