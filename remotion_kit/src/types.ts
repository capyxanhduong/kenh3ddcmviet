// Kiểu dữ liệu theo core/REMOTION_25D_SPEC.md và schema JSON của repo.

export type Norm = number; // tọa độ chuẩn hóa 0..1 theo khung 1920 x 1080
export type Frame = number; // frame tính từ đầu shot
export type Skin = 'investigation' | 'science_history';
export type BadgeKind = 'Simplified visualization' | 'AD';

export type ShotProps<T> = T & {
  shotId: string;
  durationInFrames: number;
  skin: Skin;
};

export type ForeignQuote = {
  original: string;
  translation: string;
  language: string;
  speaker: string;
  year?: string;
  style: 'typewriter' | 'subtitle';
  startFrame: Frame;
  endFrame: Frame;
};

export type Shot = {
  id: string;
  act?: string;
  type: '3D' | '2.5D' | 'ARCHIVAL';
  duration_sec: number;
  vo_cue?: string;
  component?: string;
  skin?: Skin;
  props?: Record<string, unknown>;
  source_id?: string | null;
  top_right_badge?: BadgeKind | null;
  foreign_quote?: ForeignQuote;
};

export type Storyboard = {
  episode_id: string;
  fps: number;
  width: number;
  height: number;
  style_skin: Skin;
  shots: Shot[];
};

export type Source = {
  id: string;
  type: string;
  file: string | null;
  source_label: string;
  needs_censor: boolean;
  censor_boxes: {x: Norm; y: Norm; w: Norm; h: Norm; start: number; end: number}[]; // start/end tính bằng giây
  top_right_badge: BadgeKind | null;
};

export type CreditRole = {role: string; roleVi: string; names: string[]};

export type CreditsFile = {roles: {role: string; role_vi: string; names: string[]}[]};

export type TranscriptSync = {shots?: {id: string; durationInFrames: number}[]};
