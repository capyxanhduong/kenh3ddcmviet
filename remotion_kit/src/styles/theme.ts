import { Easing } from 'remotion';
import { loadFont as loadInter } from '@remotion/google-fonts/Inter';
import { loadFont as loadMontserrat } from '@remotion/google-fonts/Montserrat';
import { loadFont as loadJetBrainsMono } from '@remotion/google-fonts/JetBrainsMono';
import { loadFont as loadMerriweather } from '@remotion/google-fonts/Merriweather';

const inter = loadInter('normal', { weights: ['400', '600', '700'], subsets: ['vietnamese', 'latin'] });
const montserrat = loadMontserrat('normal', { weights: ['700', '800'], subsets: ['vietnamese', 'latin'] });
const jetbrains = loadJetBrainsMono('normal', { weights: ['400', '700'], subsets: ['vietnamese', 'latin'] });
const merriweather = loadMerriweather('normal', { weights: ['400', '700'], subsets: ['vietnamese', 'latin'] });

export const FONTS = {
  sans: inter.fontFamily,
  display: montserrat.fontFamily,
  mono: jetbrains.fontFamily,
  serif: merriweather.fontFamily,
};

export const COLORS = {
  // Skin A — Collage Điều tra / Hiện đại
  collageBg: '#0B1418',
  collageDark: '#111315',
  accentRed: '#D92B2B',
  accentTeal: '#1E6B7B',
  textPrimary: '#F2F4F7',
  textMuted: '#98A2B3',

  // Skin B — Phosphor CRT / Lịch sử
  crtBg: '#050A06',
  phosphorGreen: '#39FF14',
  phosphorAmber: '#FFB000',
  paperLight: '#EFEAD8',
  paperInk: '#1A1A1A',
  woodDark: '#1E1510',
};

// Bảng màu đo theo research/ref_frames/master_bible/08..15 và 17. Component 2.5D chỉ lấy màu ở đây.
export const BIBLE = {
  ocean: '#0B2A2D', oceanDeep: '#06191C', land: '#98A48C', bleedRed: '#E8231C',
  wood: '#3B2416', woodDeep: '#180E08', mapPaper: '#DCD8C2',
  photoPaper: '#E9E3D3', photoMount: '#B9AD93', photoEmpty: '#4A4A4A',
  docBg: '#10161D', docText: '#A9AFB6',
  quoteBg: '#1F343B', quoteBgDeep: '#0E1A1F', labelDark: '#1B1B1B',
  boardBg: '#1B1A19', boardGlow: '#3A1512',
  chartBg: '#0D1015', chartAxis: '#C9CDD3',
  red: '#E23A2C', redDeep: '#8E1B14', blue: '#2F7BFF', splitBg: '#07080A',
  felt: '#0A0C0F', thread: '#A91F24', tape: 'rgba(226, 208, 150, 0.82)', note: '#E4D9B8',
  pin: '#8D9196', white: '#F2F0EA', muted: '#9AA0A6', ink: '#1A1A1A',
};

export const FERN_EASING = Easing.bezier(0.22, 1, 0.36, 1);
export const FPS = 30;
