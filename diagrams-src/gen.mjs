import {render} from '/Users/sapek/vaultcraft/skills/vaultcraft/scripts/.pele/node_modules/pele/dist/pele.js';
import {writeFileSync} from 'node:fs';
const out = process.argv[2];
const V = {
 light:{bg:'#faf8ff',fg:'#1f2328',muted:'#6e56cf',line:'#8b5cf6',surface:'#ffffff',alt:'#f1ebff',border:'#7c3aed',accent:'#7c3aed',card:'#e4dafc'},
 dark:{bg:'#161125',fg:'#e6edf3',muted:'#b9a6f5',line:'#a78bfa',surface:'#221a3a',alt:'#1c1530',border:'#8b5cf6',accent:'#a78bfa',card:'#3b2d66'},
};
const theme = t => `--pele-bg:${t.bg};--pele-fg:${t.fg};--pele-muted:${t.muted};--pele-line:${t.line};--pele-surface:${t.surface};--pele-surface-alt:${t.alt};--pele-border:${t.border};--pele-accent:${t.accent};--pele-radius:10px;--pele-font:-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif;`;
const PAD = 28;
function card(svg, t) {
  const [, w, h] = svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/).map(Number);
  const W = w + PAD*2, H = h + PAD*2;
  const inner = svg.replace(/^<svg/, `<svg x="${PAD}" y="${PAD}"`).replace(/ style="max-width:100%;height:auto;/, ` style="${theme(t)}`);
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}"><rect x="1" y="1" width="${W-2}" height="${H-2}" rx="16" fill="${t.bg}" stroke="${t.card}" stroke-width="2"/>${inner}</svg>`;
}
import {readFileSync} from 'node:fs';
const D = Object.fromEntries(['pipeline','reconcile'].map(k=>[k, readFileSync(new URL(`./${k}.mmd`, import.meta.url),'utf8')]));
for (const [k, src] of Object.entries(D)) {
  const {svg} = render(src);
  for (const m of ['light','dark']) writeFileSync(`${out}/diagram-${k}-${m}.svg`, card(svg, V[m]));
  console.log(k, 'ok');
}
