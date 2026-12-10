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

export const FERN_EASING = Easing.bezier(0.22, 1, 0.36, 1);
export const FPS = 30;
