// Genera la web estática en dist/ a partir de semanas/.
// Vercel lo ejecuta en cada push (ver vercel.json). Sin dependencias.
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const SRC = path.join(ROOT, 'semanas');
const OUT = path.join(ROOT, 'dist');

const pad = (n) => String(n).padStart(2, '0');
const read = (p) => (fs.existsSync(p) ? fs.readFileSync(p, 'utf8').trim() : '');

fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

const weeks = [];
for (const w of fs.readdirSync(SRC).sort()) {
  const wdir = path.join(SRC, w);
  if (!fs.statSync(wdir).isDirectory()) continue;
  const wm = w.match(/^(\d{4})-(\d{2})-(\d{2}) - (.+)$/);
  if (!wm) continue;
  const [, wy, wmo] = wm;
  const days = [];
  const folders = fs.readdirSync(wdir).filter((d) => fs.statSync(path.join(wdir, d)).isDirectory());
  folders.sort((a, b) => parseInt(a) - parseInt(b));
  for (const d of folders) {
    const dm = d.match(/^(\d+) (\S+) (\d{2})-(\d{2}) - (.+) - (\S+)$/);
    if (!dm) continue;
    const [, n, dayName, dd, mo, game, hour] = dm;
    const year = Number(mo) < Number(wmo) ? Number(wy) + 1 : Number(wy);
    const ddir = path.join(wdir, d);
    const images = fs.readdirSync(ddir).filter((f) => /\.png$/i.test(f)).sort();
    days.push({
      n: Number(n), dayName, date: `${year}-${mo}-${dd}`, ddmm: `${dd}-${mo}`, game, hour,
      folder: `semanas/${w}/${d}`,
      images,
      description: read(path.join(ddir, 'descripcion.txt')),
    });
  }
  weeks.push({ folder: w, date: `${wm[1]}-${wm[2]}-${wm[3]}`, label: wm[4], days });
}

fs.cpSync(SRC, path.join(OUT, 'semanas'), { recursive: true });
for (const f of fs.readdirSync(path.join(ROOT, 'web'))) {
  if (f === 'build.mjs') continue;
  fs.cpSync(path.join(ROOT, 'web', f), path.join(OUT, f), { recursive: true });
}
fs.writeFileSync(path.join(OUT, 'data.json'), JSON.stringify({ built: new Date().toISOString(), weeks }));
const total = weeks.reduce((a, w) => a + w.days.length, 0);
console.log(`Web generada: ${weeks.length} semanas, ${total} carruseles.`);
