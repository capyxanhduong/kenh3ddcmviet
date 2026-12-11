/** Xem nhanh 9 cảnh 2.5D (08–15, 17) với ô ảnh trống, 4 giây mỗi cảnh. Chữ và số là dữ liệu mẫu. */
import React from 'react';
import {AbsoluteFill, Sequence} from 'remotion';
import {ArchivalMediaFrame} from '../components/fern/ArchivalMediaFrame';
import {DataChartStat} from '../components/fern/DataChartStat';
import {DocumentHighlight} from '../components/fern/DocumentHighlight';
import {EvidenceBoardPan} from '../components/fern/EvidenceBoardPan';
import {RelationshipBoard} from '../components/fern/RelationshipBoard';
import {SplitScreenComparison} from '../components/fern/SplitScreenComparison';
import {TacticalVectorMap} from '../components/fern/TacticalVectorMap';
import {TestimonyQuoteCard} from '../components/fern/TestimonyQuoteCard';
import {VintageMapPins} from '../components/fern/VintageMapPins';

export const GALLERY_SCENE_FRAMES = 120;

const base = {durationInFrames: GALLERY_SCENE_FRAMES, skin: 'investigation' as const, sourceId: 'sample'};
const sample = 'Đoạn văn mẫu để kiểm tra chữ tiếng Việt có dấu trên trang hồ sơ: đường phố, nghệ thuật, chữ ký, biên bản và lời khai được chép lại.';

const scenes: React.ReactElement[] = [
  <TacticalVectorMap {...base} shotId="g08" mapSrc="" variant="modern-dark" markers={[]} regions={[{id: 'a', path: 'M 620 420 L 900 330 L 1180 470 L 1320 640 L 980 700 L 700 620 Z', startFrame: 6}]} />,
  <VintageMapPins {...base} shotId="g09" mapSrc="" photos={[{src: '', x: 0.3, y: 0.48}, {src: '', x: 0.7, y: 0.48}]} route={[{x: 0.38, y: 0.5}, {x: 0.47, y: 0.45}, {x: 0.55, y: 0.55}, {x: 0.62, y: 0.5}]} />,
  <DocumentHighlight {...base} shotId="g10" before={[sample, sample]} keyPhrase="Một sai lệch chưa được báo cáo" after={[sample, sample]} />,
  <TestimonyQuoteCard {...base} shotId="g11" photoSrc="" name="Nhân chứng mẫu" attribution="Chức danh mẫu" date="1974" quote="Chúng tôi biết dữ liệu vẫn còn đó. Nhưng lệnh đến từ cấp cao hơn nhiều." highlight="cấp cao hơn nhiều" recordLabel="Biên bản mẫu // phiên 4" />,
  <RelationshipBoard {...base} shotId="g12" left={{photoSrc: '', name: 'Nhân vật A', role: 'Nhà báo, 1974'}} right={{photoSrc: '', name: 'Nhân vật B', role: 'Giám đốc, 1974'}} linkLabel="1974" />,
  <DataChartStat {...base} shotId="g13" points={[{x: 1990, y: 10}, {x: 2000, y: 15}, {x: 2010, y: 23}, {x: 2020, y: 48}, {x: 2025, y: 88}]} markers={[2010, 2025]} yMax={100} />,
  <ArchivalMediaFrame {...base} shotId="g14" photoSrc="" caption="Ngày 15 tháng 1" />,
  <SplitScreenComparison {...base} shotId="g15" leftSrc="" rightSrc="" />,
  <EvidenceBoardPan
    {...base}
    shotId="g17"
    items={[
      {id: 'map', kind: 'map', x: 0.34, y: 0.3, width: 620, height: 440, rotationDeg: -3, circle: {x: 0.52, y: 0.46}},
      {id: 'a', kind: 'photo', x: 0.84, y: 0.28, width: 260, height: 330, rotationDeg: 2, label: 'Nghi phạm A'},
      {id: 'b', kind: 'photo', x: 0.66, y: 0.53, width: 260, height: 330, label: 'Nghi phạm B'},
      {id: 'street', kind: 'photo', x: 0.34, y: 0.76, width: 420, height: 290, rotationDeg: -4},
      {id: 'q', kind: 'note', x: 0.83, y: 0.79, width: 330, height: 210, rotationDeg: 3},
    ]}
    links={[
      {from: 'map', to: 'a'}, {from: 'map', to: 'b'}, {from: 'map', to: 'street'}, {from: 'street', to: 'b'},
      {from: 'b', to: 'a'}, {from: 'b', to: 'q'}, {from: 'street', to: 'q', startFrame: 20},
    ]}
    waypoints={[{atFrame: 0, x: 0.5, y: 0.5, zoom: 1}, {atFrame: 50, x: 0.5, y: 0.5, zoom: 1}, {atFrame: 119, x: 0.75, y: 0.55, zoom: 1.7}]}
  />,
];

export const ComponentGallery: React.FC = () => (
  <AbsoluteFill>
    {scenes.map((scene, i) => (
      <Sequence key={i} from={i * GALLERY_SCENE_FRAMES} durationInFrames={GALLERY_SCENE_FRAMES}>{scene}</Sequence>
    ))}
  </AbsoluteFill>
);
