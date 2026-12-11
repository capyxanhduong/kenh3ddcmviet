/**
 * Dựng cả tập từ dữ liệu trong thư mục tập. Thư mục tập được dùng làm "public dir",
 * nên mọi đường dẫn bên dưới là tương đối so với episodes/<tập>/.
 *
 *   npm run render:episode -- ep01            (bản thật: thiếu file nào thì dừng và liệt kê)
 *   npm run render:episode -- ep01 --draft    (bản nháp: file thiếu thành khung báo thiếu)
 *
 * Đầu vào:
 *   01_script/storyboard.json, sources.json, credits.json
 *   02_audio/transcript_sync.json        (tùy chọn; có thì lấy thời lượng từ đây)
 *   03_blender/renders/<shot>/frame_0001.png …   hoặc 03_blender/renders/<shot>.mp4
 *   archival/prepared/<source_id>.mp4    (do pipeline/archival_prep.py tạo)
 *
 * Trường tùy chọn của shot: "foreign_quote" (props của ForeignQuoteBubble, frame tính từ đầu shot),
 * "name_tags" (TornNameTag trên shot sa bàn), "transition_out" + "transition_out_variant" (TransitionOverlay).
 * Tiếng trong composition chỉ có SFX chuyển cảnh, để nghe thử. pipeline/master_assemble.py trộn âm thanh
 * thật (kể cả các SFX này, lấy từ transcript_sync.json) và bỏ tiếng của video này.
 */
import React from 'react';
import {AbsoluteFill, CalculateMetadataFunction, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ArchivalMediaFrame} from '../components/fern/ArchivalMediaFrame';
import {DataChartStat} from '../components/fern/DataChartStat';
import {DocumentHighlight} from '../components/fern/DocumentHighlight';
import {EvidenceBoardPan} from '../components/fern/EvidenceBoardPan';
import {RelationshipBoard} from '../components/fern/RelationshipBoard';
import {SplitScreenComparison} from '../components/fern/SplitScreenComparison';
import {VintageMapPins} from '../components/fern/VintageMapPins';
import {ChapterSplatterCard} from '../components/fern/ChapterSplatterCard';
import {DroneInfraredHud} from '../components/fern/DroneInfraredHud';
import {LaserEvidenceBoard} from '../components/fern/LaserEvidenceBoard';
import {PhosphorCrtHud} from '../components/fern/PhosphorCrtHud';
import {PolaroidDeskScene} from '../components/fern/PolaroidDeskScene';
import {PressHighlightCard} from '../components/fern/PressHighlightCard';
import {TestimonyQuoteCard} from '../components/fern/TestimonyQuoteCard';
import {TacticalVectorMap} from '../components/fern/TacticalVectorMap';
import {UnitScaleGrid} from '../components/fern/UnitScaleGrid';
import {CensorPixelMask} from '../overlays/CensorPixelMask';
import {EndCreditsPanel} from '../overlays/EndCreditsPanel';
import {ForeignQuoteBubble} from '../overlays/ForeignQuoteBubble';
import {SourceCitation} from '../overlays/SourceCitation';
import {TopRightBadge} from '../overlays/TopRightBadge';
import {TornNameTag} from '../overlays/TornNameTag';
import {TransitionOverlay, TRANSITIONS, transitionSfx} from '../overlays/TransitionOverlay';
import {FilmGrainOverlay} from '../styles/FilmGrainOverlay';
import {FONTS} from '../styles/theme';
import type {CreditRole, CreditsFile, Shot, Source, Storyboard, TranscriptSync} from '../types';

const CREDITS_FRAMES = 40;
const CENSOR_PIXEL = 32;

// Tên props hợp lệ của từng component, đúng core/REMOTION_25D_SPEC.md mục 5.
const COMPONENTS: Record<string, {component: React.FC<any>; required: string[]; optional: string[]}> = {
  ChapterSplatterCard: {component: ChapterSplatterCard, required: ['chapterNumber', 'title'], optional: ['items', 'activeIndex']},
  PressHighlightCard: {component: PressHighlightCard, required: ['outlet', 'headline', 'date', 'highlights', 'sourceId'], optional: ['excerpt', 'tiltDeg']},
  TacticalVectorMap: {component: TacticalVectorMap, required: ['mapSrc', 'variant', 'markers', 'sourceId'], optional: ['regions', 'arcs', 'zoomTo']},
  VintageMapPins: {component: VintageMapPins, required: ['mapSrc', 'photos', 'sourceId'], optional: ['route', 'routeStartFrame', 'textureSrc']},
  DocumentHighlight: {component: DocumentHighlight, required: ['before', 'keyPhrase', 'after', 'sourceId'], optional: ['highlightStartFrame']},
  RelationshipBoard: {component: RelationshipBoard, required: ['left', 'right', 'linkLabel', 'sourceId'], optional: []},
  DataChartStat: {component: DataChartStat, required: ['points', 'sourceId'], optional: ['markers', 'xTicks', 'yMax', 'unit']},
  ArchivalMediaFrame: {component: ArchivalMediaFrame, required: ['photoSrc', 'sourceId'], optional: ['caption', 'rotationDeg', 'textureSrc']},
  SplitScreenComparison: {component: SplitScreenComparison, required: ['leftSrc', 'rightSrc', 'sourceId'], optional: ['leftLabel', 'rightLabel']},
  EvidenceBoardPan: {component: EvidenceBoardPan, required: ['items', 'links', 'waypoints', 'sourceId'], optional: ['boardScale']},
  PhosphorCrtHud: {component: PhosphorCrtHud, required: ['phosphor', 'mode', 'title', 'sourceId'], optional: ['data', 'formula', 'shockwaveLaps']},
  UnitScaleGrid: {component: UnitScaleGrid, required: ['unitValue', 'symbol', 'fromTotal', 'toTotal', 'legend', 'zoomStartFrame', 'zoomEndFrame', 'sourceId'], optional: []},
  LaserEvidenceBoard: {component: LaserEvidenceBoard, required: ['nodes', 'links', 'sourceId'], optional: ['focusNodeId']},
  DroneInfraredHud: {component: DroneInfraredHud, required: ['platformLabel', 'footageSrc', 'timecode', 'targets', 'sourceId'], optional: []},
  PolaroidDeskScene: {component: PolaroidDeskScene, required: ['photos'], optional: ['stamps', 'radioSubtitle']},
  TestimonyQuoteCard: {component: TestimonyQuoteCard, required: ['photoSrc', 'name', 'quote', 'attribution', 'date', 'sourceId'], optional: ['highlight', 'recordLabel']},
};

type Media = {kind: 'video'; path: string} | {kind: 'sequence'; dir: string; lastFrame: number} | null;

export type TimelineEntry = {
  shot: Shot;
  from: number;
  durationInFrames: number;
  media: Media; // cho shot 3D và ARCHIVAL
  props: Record<string, unknown>; // cho shot 2.5D, đã bỏ đường dẫn file bị thiếu
  missing: string[];
};

export type EpisodeData = {
  episodeId: string;
  skin: Storyboard['style_skin'];
  timeline: TimelineEntry[];
  sources: Source[];
  roles: CreditRole[];
  sfxAvailable: string[]; // file SFX chuyển cảnh thật sự có trong public dir
};

export type EpisodeProps = {
  allowMissing: boolean;
  data: EpisodeData | null;
};

const readJson = async <T,>(path: string): Promise<T | null> => {
  const response = await fetch(staticFile(path));
  return response.ok ? ((await response.json()) as T) : null;
};

const exists = async (path: string) => (await fetch(staticFile(path), {method: 'HEAD'})).ok;

const frameName = (dir: string, n: number) => `${dir}/frame_${String(n).padStart(4, '0')}.png`;

const findShotRender = async (shot: Shot, frames: number): Promise<{media: Media; missing: string[]}> => {
  const video = `03_blender/renders/${shot.id}.mp4`;
  if (await exists(video)) return {media: {kind: 'video', path: video}, missing: []};
  const dir = `03_blender/renders/${shot.id}`;
  if (!(await exists(frameName(dir, 1)))) return {media: null, missing: [`${shot.id}: chưa có render 3D (${dir}/ hoặc ${video})`]};
  if (await exists(frameName(dir, frames))) return {media: {kind: 'sequence', dir, lastFrame: frames}, missing: []};
  // tìm frame cuối cùng đang có
  let low = 1;
  let high = frames;
  while (high - low > 1) {
    const mid = Math.floor((low + high) / 2);
    if (await exists(frameName(dir, mid))) low = mid;
    else high = mid;
  }
  return {media: {kind: 'sequence', dir, lastFrame: low}, missing: [`${shot.id}: render 3D mới có ${low}/${frames} frame`]};
};

/** Kiểm tra các file mà props 2.5D trỏ tới; file thiếu được thay bằng chuỗi rỗng. */
const resolveAssets = async (shot: Shot): Promise<{props: Record<string, unknown>; missing: string[]}> => {
  const props = JSON.parse(JSON.stringify(shot.props ?? {}));
  const missing: string[] = [];
  const check = async (holder: Record<string, any>, key: string) => {
    if (holder[key] && !(await exists(holder[key]))) {
      missing.push(`${shot.id}: không thấy file ${holder[key]}`);
      holder[key] = '';
    }
  };
  if ('mapSrc' in props) await check(props, 'mapSrc');
  if ('footageSrc' in props) await check(props, 'footageSrc');
  for (const key of ['photoSrc', 'leftSrc', 'rightSrc', 'textureSrc']) if (key in props) await check(props, key);
  for (const side of [props.left, props.right]) if (side) await check(side, 'photoSrc');
  for (const item of props.items ?? []) await check(item, 'src');
  for (const node of props.nodes ?? []) await check(node, 'imageSrc');
  for (const photo of props.photos ?? []) await check(photo, 'src');
  return {props, missing};
};

const validate = (storyboard: Storyboard, sources: Source[]) => {
  const errors: string[] = [];
  const sourceIds = new Set(sources.map((s) => s.id));
  for (const shot of storyboard.shots) {
    if (shot.transition_out && shot.transition_out !== 'MATCH_MOTION' && shot.transition_out !== 'HARD_CUT' && !(shot.transition_out in TRANSITIONS)) {
      errors.push(`${shot.id}: transition_out ${shot.transition_out} không hợp lệ`);
    }
    if (shot.source_id && !sourceIds.has(shot.source_id)) errors.push(`${shot.id}: source_id ${shot.source_id} không có trong sources.json`);
    if (shot.type === 'ARCHIVAL' && !shot.source_id) errors.push(`${shot.id}: shot ARCHIVAL thiếu source_id`);
    if (shot.type !== '2.5D') continue;
    const spec = COMPONENTS[shot.component ?? ''];
    if (!spec) {
      errors.push(`${shot.id}: component ${shot.component} không tồn tại`);
      continue;
    }
    const keys = Object.keys(shot.props ?? {});
    for (const key of spec.required) if (!keys.includes(key)) errors.push(`${shot.id} (${shot.component}): thiếu prop "${key}"`);
    for (const key of keys) {
      if (!spec.required.includes(key) && !spec.optional.includes(key)) errors.push(`${shot.id} (${shot.component}): prop lạ "${key}"`);
    }
  }
  return errors;
};

export const calculateEpisodeMetadata: CalculateMetadataFunction<EpisodeProps> = async ({props}) => {
  const storyboard = await readJson<Storyboard>('01_script/storyboard.json');
  const sourcesFile = await readJson<{sources: Source[]}>('01_script/sources.json');
  const credits = await readJson<CreditsFile>('01_script/credits.json');
  if (!storyboard || !sourcesFile || !credits) {
    throw new Error('Không đọc được 01_script/storyboard.json, sources.json hoặc credits.json. Hãy chạy: npm run render:episode -- <tập>');
  }
  const errors = validate(storyboard, sourcesFile.sources);
  if (errors.length) throw new Error(`storyboard.json sai schema:\n  ${errors.join('\n  ')}`);

  const sync = (await exists('02_audio/transcript_sync.json'))
    ? await readJson<TranscriptSync>('02_audio/transcript_sync.json')
    : null;

  const timeline: TimelineEntry[] = [];
  let from = 0;
  for (const shot of storyboard.shots) {
    const durationInFrames =
      sync?.shots?.find((s) => s.id === shot.id)?.durationInFrames ?? Math.round(shot.duration_sec * storyboard.fps);
    const entry: TimelineEntry = {shot, from, durationInFrames, media: null, props: {}, missing: []};
    if (shot.type === '3D') {
      Object.assign(entry, await findShotRender(shot, durationInFrames));
    } else if (shot.type === 'ARCHIVAL') {
      const path = `archival/prepared/${shot.source_id}.mp4`;
      if (await exists(path)) entry.media = {kind: 'video', path};
      else entry.missing = [`${shot.id}: chưa có ${path} (chạy pipeline/archival_prep.py)`];
    } else {
      Object.assign(entry, await resolveAssets(shot));
    }
    timeline.push(entry);
    from += durationInFrames;
  }

  const wanted = new Set<string>();
  for (const shot of storyboard.shots) {
    const sfx = shot.transition_out ? transitionSfx(shot.transition_out, shot.transition_out_variant) : null;
    if (sfx) wanted.add(sfx.file);
  }
  const sfxAvailable: string[] = [];
  const sfxMissing: string[] = [];
  for (const file of wanted) {
    if (await exists(`audio_kit/sfx/${file}`)) sfxAvailable.push(file);
    else sfxMissing.push(`chuyển cảnh: không thấy audio_kit/sfx/${file}`);
  }

  const missing = [...timeline.flatMap((t) => t.missing), ...sfxMissing];
  if (missing.length && !props.allowMissing) {
    throw new Error(`Thiếu file (thêm --draft nếu chỉ muốn xem nháp):\n  ${missing.join('\n  ')}`);
  }

  return {
    durationInFrames: from,
    fps: storyboard.fps,
    width: storyboard.width,
    height: storyboard.height,
    props: {
      ...props,
      data: {
        episodeId: storyboard.episode_id,
        skin: storyboard.style_skin,
        timeline,
        sources: sourcesFile.sources,
        roles: credits.roles.map((r) => ({role: r.role, roleVi: r.role_vi, names: r.names})),
        sfxAvailable,
      },
    },
  };
};

const MissingSlate: React.FC<{lines: string[]}> = ({lines}) => (
  <AbsoluteFill style={{backgroundColor: '#1A1D21', justifyContent: 'center', alignItems: 'center', fontFamily: FONTS.mono, color: '#FFB000', fontSize: 30, gap: 16, padding: 120, textAlign: 'center'}}>
    <div style={{fontSize: 56, fontWeight: 700}}>BẢN NHÁP — THIẾU FILE</div>
    {lines.map((line) => (
      <div key={line}>{line}</div>
    ))}
  </AbsoluteFill>
);

const FrameSequence: React.FC<{dir: string; lastFrame: number}> = ({dir, lastFrame}) => {
  const frame = useCurrentFrame();
  return <Img src={staticFile(frameName(dir, Math.min(frame + 1, lastFrame)))} style={{width: '100%', height: '100%'}} />;
};

const ShotView: React.FC<{entry: TimelineEntry; data: EpisodeData}> = ({entry, data}) => {
  const {shot, durationInFrames, media} = entry;

  if (shot.type === '2.5D') {
    const Component = COMPONENTS[shot.component as string].component;
    return <Component {...entry.props} shotId={shot.id} durationInFrames={durationInFrames} skin={shot.skin ?? data.skin} />;
  }
  if (!media) return <MissingSlate lines={entry.missing} />;
  if (media.kind === 'sequence') return <FrameSequence dir={media.dir} lastFrame={media.lastFrame} />;
  return <OffthreadVideo src={staticFile(media.path)} muted style={{width: '100%', height: '100%'}} />;
};

const ShotWithOverlays: React.FC<{entry: TimelineEntry; data: EpisodeData; fps: number}> = ({entry, data, fps}) => {
  const {shot, durationInFrames} = entry;
  const sourceId = shot.source_id ?? (entry.props.sourceId as string | undefined);
  const source = data.sources.find((s) => s.id === sourceId);
  // TacticalVectorMap tự hiện nhãn "Simplified visualization", không vẽ lần hai.
  const mapHasBadge = shot.component === 'TacticalVectorMap' && shot.top_right_badge === 'Simplified visualization';

  return (
    <AbsoluteFill>
      <ShotView entry={entry} data={data} />
      {source?.needs_censor ? (
        <CensorPixelMask
          pixelSize={CENSOR_PIXEL}
          boxes={source.censor_boxes.map((b) => ({...b, start: Math.round(b.start * fps), end: Math.round(b.end * fps)}))}
        />
      ) : null}
      {source ? <SourceCitation text={source.source_label} startFrame={0} endFrame={durationInFrames} /> : null}
      {shot.top_right_badge && !mapHasBadge ? (
        <TopRightBadge kind={shot.top_right_badge} startFrame={0} endFrame={durationInFrames} />
      ) : null}
      {shot.foreign_quote ? <ForeignQuoteBubble {...shot.foreign_quote} /> : null}
      {shot.name_tags?.map((tag) => <TornNameTag key={tag.label} {...tag} />)}
    </AbsoluteFill>
  );
};

export const EpisodeComposition: React.FC<EpisodeProps> = ({data}) => {
  const {fps} = useVideoConfig();
  if (!data) return null;
  const total = data.timeline.reduce((sum, t) => sum + t.durationInFrames, 0);

  return (
    <AbsoluteFill style={{backgroundColor: '#000000'}}>
      {data.timeline.map((entry) => (
        <Sequence key={entry.shot.id} name={entry.shot.id} from={entry.from} durationInFrames={entry.durationInFrames}>
          <ShotWithOverlays entry={entry} data={data} fps={fps} />
        </Sequence>
      ))}
      {data.timeline.slice(0, -1).map(({shot, from, durationInFrames}) => {
        if (!shot.transition_out) return null;
        const sfx = transitionSfx(shot.transition_out, shot.transition_out_variant);
        return (
          <TransitionOverlay
            key={`t-${shot.id}`}
            kind={shot.transition_out}
            variant={shot.transition_out_variant}
            cutFrame={from + durationInFrames}
            playSfx={sfx !== null && data.sfxAvailable.includes(sfx.file)}
          />
        );
      })}
      <FilmGrainOverlay opacity={0.05} seed={data.episodeId} />
      <Sequence name="EndCredits" from={Math.max(0, total - CREDITS_FRAMES)}>
        <EndCreditsPanel roles={data.roles} />
      </Sequence>
    </AbsoluteFill>
  );
};
