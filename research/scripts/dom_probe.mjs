#!/usr/bin/env node
/**
 * dom_probe.mjs — Batch headless Edge CDP renderer, screenshotter, and DOM/CSS default extractor.
 *
 * Usage:
 *   node dom_probe.mjs <manifest.json>
 *
 * Manifest items: [{ "id": "...", "htmlPath": "...", "outDir": "..." }, ...]
 * Writes `<outDir>/shot_1200.png`, `<outDir>/shot_1440.png`, and `<outDir>/probe.json`.
 */

import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

function findBrowser() {
  const candidates = [
    process.env.DEVKIT_BROWSER_PATH,
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
  ].filter(Boolean);
  for (const p of candidates) {
    if (existsSync(p)) return p;
  }
  return null;
}

class CdpClient {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.id = 0;
    this.pending = new Map();
    this.events = [];
    this.ready = new Promise((res, rej) => {
      this.ws.onopen = res;
      this.ws.onerror = (e) => rej(new Error(e?.message || 'CDP WS error'));
    });
    this.ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { res, rej } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) rej(new Error(msg.error.message));
        else res(msg.result);
      } else if (msg.method) {
        this.events.push(msg);
      }
    };
  }
  send(method, params = {}, sessionId) {
    const id = ++this.id;
    const payload = sessionId ? { id, method, params, sessionId } : { id, method, params };
    return new Promise((res, rej) => {
      this.pending.set(id, { res, rej });
      this.ws.send(JSON.stringify(payload));
    });
  }
  close() {
    try { this.ws.close(); } catch {}
  }
}

function buildProbeExpression() {
  return `(() => {
    const rgbToHex = (str) => {
      if (!str || str === 'transparent') return null;
      const m = str.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
      if (!m) return null;
      if (m[4] !== undefined && parseFloat(m[4]) === 0) return null;
      const h = (n) => Number(n).toString(16).padStart(2, '0');
      return '#' + h(m[1]) + h(m[2]) + h(m[3]);
    };
    const relLum = (hex) => {
      if (!hex) return 1.0;
      const rgb = [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255)
        .map(c => c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));
      return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2];
    };
    const contrast = (h1, h2) => {
      const l1 = relLum(h1), l2 = relLum(h2);
      return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    };
    const resolveBg = (el) => {
      let cur = el;
      while (cur && cur.nodeType === 1) {
        const bg = rgbToHex(getComputedStyle(cur).backgroundColor);
        if (bg) return bg;
        cur = cur.parentElement;
      }
      return rgbToHex(getComputedStyle(document.body).backgroundColor) || '#ffffff';
    };

    const bodyStyle = getComputedStyle(document.body);
    const bodyBg = rgbToHex(bodyStyle.backgroundColor) || '#ffffff';
    const bodyColor = rgbToHex(bodyStyle.color) || '#000000';
    const bodyFont = bodyStyle.fontFamily || '';
    const h1 = document.querySelector('h1');
    const h1Style = h1 ? getComputedStyle(h1) : null;
    const h1Rect = h1 ? h1.getBoundingClientRect() : null;

    const heroEl = document.querySelector('header + section, main > section, section, header, .hero') || document.body;
    const heroStyle = getComputedStyle(heroEl);
    const heroBg = resolveBg(heroEl);
    const heroBgImg = heroStyle.backgroundImage || 'none';

    const ctaEl = document.querySelector('a.btn, a[class*="btn"], a[class*="cta"], button[class*="btn"], button[class*="cta"], main button, section a[href], header a[href]');
    const ctaBg = ctaEl ? (rgbToHex(getComputedStyle(ctaEl).backgroundColor) || resolveBg(ctaEl)) : null;

    // Inspect CSS variables & gradients in stylesheets
    let cssVarCount = 0;
    let styleText = '';
    for (const s of document.querySelectorAll('style')) {
      styleText += '\\n' + (s.textContent || '');
    }
    const varMatches = styleText.match(/--[a-zA-Z0-9_-]+\\s*:/g);
    cssVarCount = varMatches ? new Set(varMatches.map(x => x.replace(/:$/, '').trim())).size : 0;

    // 3-card row detection: grid or horizontal flex with >=3 visible sibling card-like children
    let hasThreeCardRow = false;
    let maxRowCards = 0;
    for (const parent of document.querySelectorAll('section, main, div')) {
      const st = getComputedStyle(parent);
      const kids = Array.from(parent.children).filter(c => {
        const cs = getComputedStyle(c);
        const r = c.getBoundingClientRect();
        return cs.display !== 'none' && r.width > 120 && r.height > 60 && !['SCRIPT','STYLE','HEADER','NAV'].includes(c.tagName);
      });
      if (kids.length >= 3 && (st.display.includes('grid') || (st.display.includes('flex') && st.flexDirection !== 'column'))) {
        const ys = kids.slice(0, 3).map(k => Math.round(k.getBoundingClientRect().top / 20));
        if (new Set(ys).size === 1) {
          hasThreeCardRow = true;
          maxRowCards = Math.max(maxRowCards, kids.length);
        }
      }
    }

    // Contrast & overflow checks
    let lowContrastCount = 0;
    const textEls = document.querySelectorAll('h1, h2, h3, p, a, button, li, label');
    for (const el of textEls) {
      const st = getComputedStyle(el);
      const r = el.getBoundingClientRect();
      if (st.display === 'none' || st.visibility === 'hidden' || r.width === 0 || r.height === 0) continue;
      if (!(el.textContent || '').trim()) continue;
      const fg = rgbToHex(st.color);
      const bg = resolveBg(el);
      if (fg && bg) {
        const fs = parseFloat(st.fontSize) || 16;
        const large = fs >= 24 || (fs >= 18.66 && parseInt(st.fontWeight, 10) >= 700);
        if (contrast(fg, bg) < (large ? 3.0 : 4.5)) lowContrastCount++;
      }
    }

    // Bordered boxes count
    let borderedBoxes = 0;
    for (const el of document.querySelectorAll('div, section, article, aside, form')) {
      const st = getComputedStyle(el);
      if (parseFloat(st.borderTopWidth) > 0 && rgbToHex(st.borderTopColor)) borderedBoxes++;
    }

    // Layout tree up to depth 2 (top sections & immediate blocks, <=45 nodes) for fast Zhang-Shasha TED
    let nodeBudget = 45;
    const buildTree = (el, depth) => {
      if (!el || el.nodeType !== 1 || depth > 2 || nodeBudget <= 0) return null;
      const st = getComputedStyle(el);
      if (st.display === 'none' || st.visibility === 'hidden') return null;
      const r = el.getBoundingClientRect();
      if (r.width < 10 || r.height < 10) return null;
      const tag = el.tagName.toLowerCase();
      if (['script', 'style', 'noscript', 'svg', 'path'].includes(tag)) return null;
      nodeBudget--;
      const role = tag === 'div' ? (el.querySelector('h1,h2') ? 'hero_or_block' : (r.width < 500 && r.height > 80 ? 'card' : 'div')) : tag;
      const areaBucket = r.width * r.height > 300000 ? 'L' : (r.width * r.height > 60000 ? 'M' : 'S');
      const kids = [];
      for (const c of el.children) {
        const kn = buildTree(c, depth + 1);
        if (kn) kids.push(kn);
        if (kids.length >= 8 || nodeBudget <= 0) break;
      }
      return { label: role + ':' + areaBucket, children: kids };
    };

    const brokenImages = Array.from(document.querySelectorAll('img')).filter(i => !i.complete || i.naturalWidth === 0).length;
    const interactiveCount = document.querySelectorAll('button, input, select, textarea, form, details, [role="tab"], [role="dialog"]').length;
    const landmarks = {
      header: document.querySelectorAll('header').length,
      nav: document.querySelectorAll('nav').length,
      main: document.querySelectorAll('main').length,
      footer: document.querySelectorAll('footer').length,
      section: document.querySelectorAll('section').length,
    };

    return {
      vw: window.innerWidth,
      scrollWidth: document.documentElement.scrollWidth,
      scrollHeight: document.documentElement.scrollHeight,
      overflowDesktop: document.documentElement.scrollWidth > window.innerWidth + 1,
      bodyBg,
      bodyColor,
      bodyLum: relLum(bodyBg),
      bodyFont,
      bodyFontSize: parseFloat(bodyStyle.fontSize) || 16,
      h1Font: h1Style ? h1Style.fontFamily : null,
      h1FontSize: h1Style ? parseFloat(h1Style.fontSize) : null,
      h1VisibleAboveFold: !!(h1 && h1Rect && h1Rect.height > 0 && h1Rect.top < window.innerHeight && h1Style.visibility !== 'hidden' && parseFloat(h1Style.opacity) > 0),
      heroBg,
      heroHasGradient: /gradient\\(/i.test(heroBgImg) || /gradient\\(/i.test(bodyStyle.backgroundImage || '') || /gradient\\(/i.test(styleText),
      ctaBg,
      cssVarCount,
      hasThreeCardRow,
      maxRowCards,
      borderedBoxes,
      lowContrastCount,
      brokenImages,
      interactiveCount,
      landmarks,
      svgCount: document.querySelectorAll('svg').length,
      imgCount: document.querySelectorAll('img').length,
      wordCount: (document.body.innerText || '').trim().split(/\\s+/).filter(Boolean).length,
      styleTextSample: styleText.slice(0, 6000),
      layoutTree: buildTree(document.body, 0) || { label: 'body:L', children: [] },
    };
  })()`;
}

async function main() {
  const manifestPath = process.argv[2];
  if (!manifestPath) {
    console.error('Usage: node dom_probe.mjs <manifest.json>');
    process.exit(2);
  }
  const rawManifest = (await readFile(resolve(manifestPath), 'utf-8')).replace(/^\uFEFF/, '');
  const items = JSON.parse(rawManifest);
  const browser = findBrowser();
  if (!browser) throw new Error('No Chromium/Edge binary found');

  const profileDir = await mkdtemp(join(tmpdir(), 'dom-probe-'));
  const proc = spawn(
    browser,
    ['--headless=new', '--disable-gpu', '--no-sandbox', '--remote-debugging-port=0', '--user-data-dir=' + profileDir, 'about:blank'],
    { stdio: ['ignore', 'pipe', 'pipe'] }
  );

  let cdp = null;
  try {
    const wsUrl = await new Promise((resWs, rejWs) => {
      const timer = setTimeout(() => rejWs(new Error('CDP timeout')), 15000);
      proc.stderr.on('data', (chunk) => {
        const m = chunk.toString().match(/DevTools listening on (ws:\/\/[^\s]+)/);
        if (m) { clearTimeout(timer); resWs(m[1]); }
      });
      proc.on('exit', (code) => { clearTimeout(timer); rejWs(new Error('Browser exit ' + code)); });
    });

    cdp = new CdpClient(wsUrl);
    await cdp.ready;
    const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
    await cdp.send('Page.enable', {}, sessionId);
    await cdp.send('Runtime.enable', {}, sessionId);

    for (const item of items) {
      await mkdir(item.outDir, { recursive: true });
      const fileUrl = pathToFileURL(resolve(item.htmlPath)).href;
      cdp.events = [];

      // 1. Desktop 1440x900 probe + screenshot
      await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false }, sessionId);
      await cdp.send('Page.navigate', { url: fileUrl }, sessionId);
      await new Promise((r) => setTimeout(r, 350));
      const eval1440 = await cdp.send('Runtime.evaluate', { returnByValue: true, expression: buildProbeExpression() }, sessionId);
      const probe = eval1440?.result?.value || {};
      const shot1440 = await cdp.send('Page.captureScreenshot', { format: 'png' }, sessionId);
      await writeFile(join(item.outDir, 'shot_1440.png'), Buffer.from(shot1440.data, 'base64'));

      // 2. Design Theater 1200x1200 screenshot
      await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1200, height: 1200, deviceScaleFactor: 1, mobile: false }, sessionId);
      await new Promise((r) => setTimeout(r, 200));
      const shot1200 = await cdp.send('Page.captureScreenshot', { format: 'png' }, sessionId);
      await writeFile(join(item.outDir, 'shot_1200.png'), Buffer.from(shot1200.data, 'base64'));

      // 3. Mobile 390x844 overflow check
      await cdp.send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true }, sessionId);
      await new Promise((r) => setTimeout(r, 200));
      const evalMob = await cdp.send('Runtime.evaluate', {
        returnByValue: true,
        expression: '({ scrollWidth: document.documentElement.scrollWidth, innerWidth: window.innerWidth, overflowMobile: document.documentElement.scrollWidth > window.innerWidth + 1 })'
      }, sessionId);
      probe.overflowMobile = evalMob?.result?.value?.overflowMobile ?? null;
      probe.runtimeExceptions = cdp.events.filter(e => e.method === 'Runtime.exceptionThrown').length;
      probe.id = item.id;

      await writeFile(join(item.outDir, 'probe.json'), JSON.stringify(probe, null, 2));
    }
    console.log(JSON.stringify({ probed: items.length }));
  } finally {
    if (cdp) cdp.close();
    try { proc.kill(); } catch {}
    await rm(profileDir, { recursive: true, force: true }).catch(() => {});
  }
}

main().catch((err) => { console.error(err); process.exit(1); });
