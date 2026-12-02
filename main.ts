// Entry program for the make.fun bounty
// post-x-the-agent-builds-a-game-from-20261202-0800.
//
// The entry is the X post carrying the video, so all this program does is
// hand its address over: copy POST.json from the repository into the
// output directory the runner names. Node 22, standard library only —
// no network, no clock, no other input.
//
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
import { copyFileSync, existsSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const botDir = process.env.MAKEFUN_BOT_DIR || '.';
const outDir = process.env.MAKEFUN_OUTPUT_DIR || 'out';

const source = join(botDir, 'POST.json');
if (!existsSync(source)) {
  console.error('POST.json not found in ' + botDir + ' — post the video first.');
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
const target = join(outDir, 'POST.json');
copyFileSync(source, target);
console.log('copied ' + source + ' -> ' + target);
