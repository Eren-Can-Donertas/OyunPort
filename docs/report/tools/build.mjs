#!/usr/bin/env node
// OyunPort final raporunu docs/report/src/rapor.html kaynağından PDF'e derler.
//
//   node docs/report/tools/build.mjs            -> dist/BIL372_OyunPort_Final_Rapor_TESLIM.pdf
//
// Adımlar:
//   1. python3 docs/report/tools/make_assets.py   (kırpılmış ekranlar, Şekil 4–5 SVG, indeks tablosu)
//   2. <pre data-file> bloklarını kaynak dosyalardan BİREBİR doldurur; <pre data-verify> satırlarını dosyada arar
//      (bulunamazsa derleme hata verir) ve data-include parçalarını ekler.
//   3. 1. geçiş: başlıklara görünmez sayfa işaretleri koyup PDF üretir, pdftotext ile her başlığın sayfasını bulur.
//   4. 2. geçiş: içindekiler sayfa numaralarıyla son PDF'i üretir ve her başlığın beklenen sayfada olduğunu doğrular.
// Bağımlılık: Node 22 (yerleşik WebSocket), google-chrome, python3 + Pillow, poppler-utils (pdftotext, pdfinfo).
// Chrome varsayılan sandbox ile, geçici profil kullanılarak çalıştırılır; ek güvenlik bayrağı verilmez.
import { spawn, execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync, mkdirSync, mkdtempSync, rmSync, copyFileSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../../..');
const REPORT = join(ROOT, 'docs/report');
const BUILD = join(REPORT, 'build');
const DIST = join(ROOT, 'dist');
const OUT_PDF = join(DIST, process.env.OUT_NAME ?? 'BIL372_OyunPort_Final_Rapor_TESLIM.pdf');
const CHROME = process.env.CHROME ?? 'google-chrome';
const PORT = 9347;
mkdirSync(BUILD, { recursive: true });
mkdirSync(DIST, { recursive: true });

const log = (...a) => console.log('[build]', ...a);
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const unesc = (s) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&amp;/g, '&');

// ------------------------------------------------------------------ 1. varlıklar
execFileSync('python3', [join(REPORT, 'tools/make_assets.py')], { stdio: 'inherit' });

// ------------------------------------------------------------------ 2. kaynak işleme
let src = readFileSync(join(REPORT, 'src/rapor.html'), 'utf8');
const attr = (tag, name) => {
  const m = tag.match(new RegExp(`${name}="([^"]*)"`));
  return m ? unesc(m[1]) : null;
};
const extracts = [];

function extract(file, from, to) {
  const lines = readFileSync(join(ROOT, file), 'utf8').split('\n');
  const start = lines.findIndex((l) => l.startsWith(from));
  if (start < 0) throw new Error(`${file}: "${from}" bulunamadı`);
  let end = -1;
  for (let i = start; i < lines.length; i++) {
    if (to ? lines[i].includes(to) : lines[i].trimEnd().endsWith(';')) { end = i; break; }
  }
  if (end < 0) throw new Error(`${file}: "${from}" bloğunun sonu bulunamadı`);
  extracts.push({ file, from, lines: `${start + 1}-${end + 1}` });
  return { text: lines.slice(start, end + 1).join('\n'), range: `satır ${start + 1}–${end + 1}` };
}

// <pre ... data-file="..." data-from="..." [data-to="..."] data-caption="..."></pre>
src = src.replace(/<pre([^>]*\bdata-file="[^"]*"[^>]*)><\/pre>/g, (_, a) => {
  const file = attr(a, 'data-file');
  const { text, range } = extract(file, attr(a, 'data-from'), attr(a, 'data-to'));
  const cls = attr(a, 'class') ?? 'sql';
  const cap = attr(a, 'data-caption') ?? file;
  return `<pre class="${cls}"><span class="src">${esc(cap)} · <code>${esc(file.split('/').pop())}</code> ${range}</span>${esc(text)}</pre>`;
});

// <pre ... data-verify="file">satırlar</pre>: "--" ile başlamayan her satır dosyada aynen bulunmalı.
const verified = [];
src = src.replace(/<pre([^>]*\bdata-verify="[^"]*"[^>]*)>([\s\S]*?)<\/pre>/g, (_, a, body) => {
  const file = attr(a, 'data-verify');
  const content = readFileSync(join(ROOT, file), 'utf8').split('\n').map((l) => l.trim());
  const text = unesc(body);
  for (const line of text.split('\n')) {
    const t = line.trim();
    if (!t || t.startsWith('--')) continue;
    if (!content.some((c) => c === t || c.includes(t))) throw new Error(`${file}: satır bulunamadı: ${t}`);
    verified.push(`${file}: ${t}`);
  }
  const cap = attr(a, 'data-caption') ?? file;
  return `<pre class="sql"><span class="src">${esc(cap)}</span>${body}</pre>`;
});

// <div data-include="assets/x.html"></div>
src = src.replace(/<div data-include="([^"]+)"><\/div>/g, (_, p) => readFileSync(join(BUILD, p), 'utf8'));

// İçindekiler başlıkları
const heads = [];
src.replace(/<(h[1-3]) id="([^"]+)" data-toc="(\d)">([\s\S]*?)<\/\1>/g, (_, tag, id, lvl, inner) => {
  heads.push({ id, lvl: Number(lvl), text: inner.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim() });
});
if (heads.length < 10) throw new Error('içindekiler başlıkları bulunamadı');

function render(pages, withMarkers) {
  let html = src;
  const rows = heads.map((h) => `<div class="row l${h.lvl}"><span class="t">${esc(h.text)}</span><span class="dots"></span>`
    + `<span class="p">${pages ? pages[h.id] : '00'}</span></div>`).join('\n');
  html = html.replace('<div class="toc" data-toc></div>', `<div class="toc">${rows}</div>`);
  if (withMarkers) {
    html = html.replace(/(<(h[1-3]) id="([^"]+)" data-toc="\d">)/g, (_, open, tag, id) => `${open}<span class="pm">@@P:${id}@@</span>`);
  }
  return html;
}

// ------------------------------------------------------------------ Chrome / CDP
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const profile = mkdtempSync(join(tmpdir(), 'oyunport-report-chrome-'));
const chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  `--user-data-dir=${profile}`, `--remote-debugging-port=${PORT}`, 'about:blank'],
{ stdio: 'ignore' });
let target;
for (let i = 0; i < 60 && !target; i++) {
  await sleep(200);
  try { target = (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).find((t) => t.type === 'page'); } catch { /* bekle */ }
}
if (!target) throw new Error('Chrome başlatılamadı');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r, { once: true }));
let seq = 0;
const pending = new Map();
const waiters = [];
ws.addEventListener('message', (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) {
    const { res, rej } = pending.get(m.id);
    pending.delete(m.id);
    m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result);
  } else if (m.method) {
    for (const w of [...waiters]) if (w.method === m.method) { waiters.splice(waiters.indexOf(w), 1); w.res(m.params); }
  }
});
const send = (method, params = {}) => new Promise((res, rej) => { const id = ++seq; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
const once = (method) => new Promise((res) => waiters.push({ method, res }));

async function toPdf(html, out) {
  const file = join(BUILD, 'rapor.html');
  writeFileSync(file, html);
  await send('Page.enable');
  const loaded = once('Page.loadEventFired');
  await send('Page.navigate', { url: pathToFileURL(file).href });
  await loaded;
  await send('Runtime.evaluate', {
    expression: 'Promise.all([document.fonts.ready, ...[...document.images].map(i => i.complete ? 1 : new Promise(r => { i.onload = i.onerror = r; }))]).then(() => [...document.images].filter(i => !i.naturalWidth).map(i => i.src))',
    awaitPromise: true, returnByValue: true,
  }).then((r) => { if (r.result.value?.length) throw new Error('Yüklenemeyen görseller: ' + r.result.value.join(', ')); });
  const { data } = await send('Page.printToPDF', {
    preferCSSPageSize: true, printBackground: true, displayHeaderFooter: false,
    generateDocumentOutline: true, generateTaggedPDF: true, transferMode: 'ReturnAsBase64',
  });
  writeFileSync(out, Buffer.from(data, 'base64'));
}

function pageTexts(pdf) {
  return execFileSync('pdftotext', ['-layout', pdf, '-'], { encoding: 'utf8', maxBuffer: 64 << 20 }).split('\f');
}

try {
  copyFileSync(join(REPORT, 'src/rapor.css'), join(BUILD, 'rapor.css'));
  // 1. geçiş
  const pass1 = join(BUILD, 'pass1.pdf');
  await toPdf(render(null, true), pass1);
  const pages = {};
  pageTexts(pass1).forEach((t, i) => { for (const m of t.matchAll(/@@P:([\w-]+)@@/g)) pages[m[1]] ??= i + 1; });
  const missing = heads.filter((h) => !pages[h.id]).map((h) => h.id);
  if (missing.length) throw new Error('Sayfası bulunamayan başlıklar: ' + missing.join(', '));
  log('1. geçiş tamam:', Object.keys(pages).length, 'başlık');

  // 2. geçiş
  await toPdf(render(pages, false), OUT_PDF);
  const texts = pageTexts(OUT_PDF);
  const norm = (s) => s.replace(/\s+/g, ' ');
  const bad = heads.filter((h) => !norm(texts[pages[h.id] - 1] ?? '').includes(norm(h.text).slice(0, 24)));
  if (bad.length) throw new Error('Başlık beklenen sayfada değil: ' + bad.map((h) => `${h.id}→s.${pages[h.id]}`).join(', '));
  if (texts.some((t) => t.includes('@@P:'))) throw new Error('Son PDF işaret metni içeriyor');
  const info = execFileSync('pdfinfo', [OUT_PDF], { encoding: 'utf8' });
  writeFileSync(join(BUILD, 'build-report.json'), JSON.stringify({
    output: OUT_PDF.replace(ROOT + '/', ''), pages: Number(info.match(/Pages:\s+(\d+)/)[1]), toc: heads.map((h) => ({ ...h, page: pages[h.id] })),
    extracts, verified,
  }, null, 2));
  log('PDF:', OUT_PDF.replace(ROOT + '/', ''), '—', info.match(/Pages:\s+(\d+)/)[1], 'sayfa');
} finally {
  try { await send('Browser.close'); } catch { /* yok */ }
  chrome.kill();
  await sleep(300);
  rmSync(profile, { recursive: true, force: true });
}
