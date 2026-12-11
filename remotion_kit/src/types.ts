// Kiểu dữ liệu theo core/REMOTION_25D_SPEC.md và schema JSON của repo.

export type Norm = number; // tọa độ chuẩn hóa 0..1 theo khung 1920 x 1080
export type Frame = number; // frame tính từ đầu shot
export type Skin = 'investigation' | 'science_history';
export type BadgeKind = 'Simplified visualization' | 'AD';

export type TransitionOut = 'BLACK_BEAT' | 'FOG_WIPE' | 'FLASH_STING' | 'MATCH_MOTION' | 'HARD_CUT';

// x, y chuẩn hóa: đầu mũi nhọn của nhãn, ngay trên đầu nhân vật. appearAtFrame tính từ đầu shot.
export type NameTag = {label: string; x: Norm; y: Norm; appearAtFrame?: Frame};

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
  scene_type?: string; // mã 01–17 trong core/DIRECTOR_REASONING_PLAYBOOK.md
  component?: string;
  skin?: Skin;
  props?: Record<string, unknown>;
  source_id?: string | null;
  top_right_badge?: BadgeKind | null;
  foreign_quote?: ForeignQuote;
  transition_out?: TransitionOut;
  transition_out_variant?: 'red';
  name_tags?: NameTag[];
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
