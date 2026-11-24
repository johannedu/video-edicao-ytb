// Prévia barata: quadros nos segundos pedidos, juntos numa folha (out/stills/folha.jpg).
// Uso: node scripts/stills.mjs 1.5 4 7.2 ...   (sem números: um quadro no meio de cada 2 s)
import {execSync} from 'node:child_process';
import fs from 'node:fs';
const FPS = 30;
let seg = process.argv.slice(2).map(Number).filter((n) => !Number.isNaN(n));
const pal = JSON.parse(fs.readFileSync('public/palavras.json', 'utf8'));
const dur = pal[pal.length - 1].e + 1;
if (!seg.length) seg = Array.from({length: Math.floor(dur / 2)}, (_, i) => i * 2 + 1);
fs.mkdirSync('out/stills', {recursive: true});
const arqs = [];
for (const s of seg) {
  const arq = `out/stills/q-${s.toFixed(1).padStart(5, '0')}.jpg`;
  execSync(`npx remotion still src/index.ts Edicao ${arq} --frame=${Math.round(s * FPS)} --gl=angle --image-format=jpeg --log=error`, {stdio: 'inherit'});
  arqs.push(arq);
}
const cols = Math.min(6, arqs.length), linhas = Math.ceil(arqs.length / cols);
const entradas = arqs.map((a) => `-i ${a}`).join(' ');
const filtros = arqs.map((_, i) => `[${i}:v]scale=360:-1[v${i}]`).join(';');
const lay = arqs.map((_, i) => `${(i % cols) * 360}_${Math.floor(i / cols) * 640}`).join('|');
try { execSync(`ffmpeg -y -v error ${entradas} -filter_complex "${filtros};${arqs.map((_, i) => `[v${i}]`).join('')}xstack=inputs=${arqs.length}:layout=${lay}:fill=black" out/stills/folha.jpg`, {stdio: 'inherit'}); } catch { console.log('(sem ffmpeg completo no PATH: veja os quadros soltos em out/stills)'); process.exit(0); }
console.log(`folha: out/stills/folha.jpg (${arqs.length} quadros, ${cols}x${linhas})`);
