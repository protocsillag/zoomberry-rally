// Bundles the browser game into dist/. `--dev` skips minifying.
import { build } from 'esbuild'; import fs from 'node:fs'; import path from 'node:path';
const dev = process.argv.includes('--dev'); const root = path.resolve(import.meta.dirname, '..');
fs.mkdirSync(root + '/dist', { recursive: true });
await build({ entryPoints: { game: root + '/src/client/main.js' }, bundle: true, format: 'esm', outdir: root + '/dist', minify: !dev, sourcemap: false, target: ['safari16', 'chrome110'], loader: { '.woff2': 'dataurl', '.woff': 'empty', '.css': 'css' }, logLevel: 'warning' });
fs.copyFileSync(root + '/src/client/index.html', root + '/dist/index.html');
fs.cpSync(root + '/public/thumbs', root + '/dist/thumbs', { recursive: true }); fs.mkdirSync(root + '/dist/models', { recursive: true });
const groups = { space: /^sp_/, lava: /^vo_/, city: /^ci_/, budapest: /^bp_/, racers: /^(?!sp_|vo_|ci_|bp_)/ }; const all = fs.readdirSync(root + '/public/models').filter(f => f.endsWith('.glb')).map(f => f.slice(0, -4));
for (const [id, re] of Object.entries(groups)) { const ix = {}, parts = []; let o = 0; for (const n of all.filter(n => re.test(n))) { const b = fs.readFileSync(`${root}/public/models/${n}.glb`); ix[n] = [o, b.length]; parts.push(b); o += b.length; } const j = Buffer.from(JSON.stringify(ix)); const h = Buffer.alloc(4); h.writeUInt32LE(j.length); fs.writeFileSync(`${root}/dist/models/${id}.bin`, Buffer.concat([h, j, ...parts])); }
