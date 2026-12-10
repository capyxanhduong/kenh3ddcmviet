// Chạy Remotion CLI với thư mục tạm nội bộ remotion_kit/.tmp, tránh lỗi "Permission denied"
// khi FFmpeg ghi vào %TEMP% trên Windows. Không cần đặt $env:TEMP bằng tay.
//
//   node scripts/remotion.mjs <tham số của remotion>
//   node scripts/remotion.mjs episode <tập> [--draft] [--out=file.mp4] [tham số remotion khác]
import {spawnSync} from 'node:child_process';
import {cpSync, existsSync, mkdirSync, writeFileSync} from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const kit = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const tmp = path.join(kit, '.tmp');
mkdirSync(tmp, {recursive: true});

const fail = (message) => {
  console.error(`LỖI: ${message}`);
  process.exit(1);
};

let args = process.argv.slice(2);

if (args[0] === 'episode') {
  const [, name, ...rest] = args;
  if (!name || name.startsWith('--')) fail('cách dùng: npm run render:episode -- <tập> [--draft] [--out=file.mp4]');
  // nhận tên tập (episodes/<tên>) hoặc đường dẫn tới thư mục tập
  const dir = [path.resolve(kit, '..', 'episodes', name), path.resolve(name)].find((d) =>
    existsSync(path.join(d, '01_script', 'storyboard.json')),
  );
  if (!dir) fail(`không thấy 01_script/storyboard.json cho tập "${name}"`);

  // Thư mục tập là public dir, nên SFX chuyển cảnh phải nằm trong đó (file .mp3 đã bị .gitignore chặn).
  const sfx = path.resolve(kit, '..', 'audio_kit', 'sfx');
  if (existsSync(sfx)) cpSync(sfx, path.join(dir, 'audio_kit', 'sfx'), {recursive: true});

  const draft = rest.includes('--draft');
  const outArg = rest.find((a) => a.startsWith('--out='));
  const out = outArg
    ? path.resolve(outArg.slice('--out='.length))
    : path.join(dir, '04_remotion', draft ? 'out_draft.mp4' : 'out.mp4');
  const props = path.join(tmp, 'episode-props.json');
  writeFileSync(props, JSON.stringify({allowMissing: draft, data: null}));

  args = [
    'render', 'src/index.ts', 'Episode', out,
    `--public-dir=${dir}`,
    `--props=${props}`,
    '--concurrency=2',
    '--codec=h264',
    '--crf=16',
    '--color-space=bt709',
    ...rest.filter((a) => a !== '--draft' && !a.startsWith('--out=')),
  ];
}

const cli = path.join(kit, 'node_modules', '@remotion', 'cli', 'remotion-cli.js');
if (!existsSync(cli)) fail('chưa cài thư viện. Chạy: npm install');

const result = spawnSync(process.execPath, [cli, ...args], {
  cwd: kit,
  stdio: 'inherit',
  env: {...process.env, TEMP: tmp, TMP: tmp, TMPDIR: tmp},
});
if (result.error) fail(result.error.message);
process.exit(result.status ?? 1);
