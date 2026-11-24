// Render final 1080×1920 + masterização em −14 LUFS (pico −1,5 dBTP). Saída: out/final.mp4
// A masterização usa o ffmpeg completo do PATH (o do Remotion não imprime a medição do loudnorm).
// Uso: node scripts/render.mjs            (render + masterização)
//      node scripts/render.mjs --so-master (só refaz a masterização do out/bruto.mp4)
import {execSync, spawnSync} from 'node:child_process';
const run = (c) => execSync(c, {stdio: 'inherit'});
if (!process.argv.includes('--so-master'))
  run('npx remotion render src/index.ts Edicao out/bruto.mp4 --gl=angle --codec=h264 --crf=17 --color-space=bt709 --pixel-format=yuv420p --log=warn');
const med = spawnSync('ffmpeg', ['-hide_banner', '-i', 'out/bruto.mp4', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], {shell: true, encoding: 'utf8'});
const txt = (med.stderr || '') + (med.stdout || '');
const j = JSON.parse(txt.slice(txt.lastIndexOf('{'), txt.lastIndexOf('}') + 1));
run(`ffmpeg -y -v error -i out/bruto.mp4 -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true" -c:v copy -c:a aac -b:a 256k -ar 48000 out/final.mp4`);
console.log(`pronto: out/final.mp4 (entrada ${j.input_i} LUFS -> -14)`);
