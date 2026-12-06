#!/usr/bin/env node
/**
 * dom_probe.mjs — Batch headless Edge CDP renderer, screenshotter, and DOM/CSS/functional extractor.
 *
 * Usage:
 *   node dom_probe.mjs <manifest.json>
 *
 * Isolates each page in its own CDP target tab with JS dialog auto-dismissal and a per-page timeout
 * so a pathological generated page cannot hang the batch.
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
    this.onEvent = null;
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
        if (this.onEvent) this.onEvent(msg);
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
    for (const { rej } of this.pending.values()) rej(new Error('CDP closed'));
    this.pending.clear();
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

    let cssVarCount = 0;
    let styleText = '';
    for (const s of document.querySelectorAll('style')) {
      styleText += '\\n' + (s.textContent || '');
    }
    const varMatches = styleText.match(/--[a-zA-Z0-9_-]+\\s*:/g);
    cssVarCount = varMatches ? new Set(varMatches.map(x => x.replace(/:$/, '').trim())).size : 0;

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

    let borderedBoxes = 0;
    for (const el of document.querySelectorAll('div, section, article, aside, form')) {
      const st = getComputedStyle(el);
      if (parseFloat(st.borderTopWidth) > 0 && rgbToHex(st.borderTopColor)) borderedBoxes++;
    }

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

function withTimeout(promise, ms, label) {
  let timer;
  const t = new Promise((_, rej) => {
    timer = setTimeout(() => rej(new Error(`Timeout after ${ms}ms (${label})`)), ms);
  });
  return Promise.race([promise, t]).finally(() => clearTimeout(timer));
}

async function probeOneItem(cdp, item) {
  await mkdir(item.outDir, { recursive: true });
  const fileUrl = pathToFileURL(resolve(item.htmlPath)).href;
  const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
  cdp.events = [];

  try {
    await cdp.send('Page.enable', {}, sessionId);
    await cdp.send('Runtime.enable', {}, sessionId);
    await cdp.send('Page.addScriptToEvaluateOnNewDocument', {
      source: 'window.alert=()=>{};window.confirm=()=>false;window.prompt=()=>null;window.open=()=>null;'
    }, sessionId);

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
    await new Promise((r) => setTimeout(r, 180));
    const shot1200 = await cdp.send('Page.captureScreenshot', { format: 'png' }, sessionId);
    await writeFile(join(item.outDir, 'shot_1200.png'), Buffer.from(shot1200.data, 'base64'));

    // 3. Mobile 390x844 overflow check
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true }, sessionId);
    await new Promise((r) => setTimeout(r, 180));
    const evalMob = await cdp.send('Runtime.evaluate', {
      returnByValue: true,
      expression: '({ scrollWidth: document.documentElement.scrollWidth, innerWidth: window.innerWidth, overflowMobile: document.documentElement.scrollWidth > window.innerWidth + 1 })'
    }, sessionId);
    probe.overflowMobile = evalMob?.result?.value?.overflowMobile ?? null;
    probe.runtimeExceptions = cdp.events.filter(e => e.method === 'Runtime.exceptionThrown').length;
    probe.consoleErrorCount = cdp.events.filter(e => e.method === 'Runtime.consoleAPICalled' && e.params?.type === 'error').length;

    // 4. Automated interactive functional verification at 1440x900
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false }, sessionId);
    await new Promise((r) => setTimeout(r, 120));
    const preErrs = probe.runtimeExceptions + probe.consoleErrorCount;
    let funcRes = {};
    try {
      const evalFunc = await cdp.send('Runtime.evaluate', {
        awaitPromise: true,
        returnByValue: true,
        expression: `(async () => {
          const snap = () => ({
            text: (document.body.innerText || '').slice(0, 6000),
            states: Array.from(document.querySelectorAll('[aria-selected],[aria-expanded],[open],.active,.hidden,input,select')).map(e =>
              e.tagName + ':' + (e.getAttribute('aria-selected')||'') + ':' + (e.getAttribute('aria-expanded')||'') + ':' + (e.open||'') + ':' + e.className + ':' + (e.value||'')
            ).join('|')
          });
          const links = Array.from(document.querySelectorAll('a[href]'));
          const brokenLinksCount = links.filter(a => {
            const h = (a.getAttribute('href') || '').trim();
            return !h || h === 'javascript:void(0)' || (h.startsWith('#') && h.length > 1 && !document.getElementById(h.slice(1)));
          }).length;

          const candidates = Array.from(document.querySelectorAll('[role="tab"], details > summary, button, select, input[type="range"], input[type="number"], input[type="text"]'))
            .filter(el => {
              const st = getComputedStyle(el);
              const r = el.getBoundingClientRect();
              return st.display !== 'none' && st.visibility !== 'hidden' && r.width > 0 && r.height > 0 && !el.disabled;
            })
            .slice(0, 6);

          let tested = 0;
          let changed = 0;
          for (const el of candidates) {
            tested++;
            const before = snap();
            try {
              const tag = el.tagName.toLowerCase();
              if (tag === 'select' && el.options && el.options.length > 1) {
                el.selectedIndex = (el.selectedIndex + 1) % el.options.length;
                el.dispatchEvent(new Event('change', { bubbles: true }));
              } else if (tag === 'input') {
                el.value = el.type === 'number' || el.type === 'range' ? '3' : 'test';
                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
              } else {
                if (el.closest('form') && el.type === 'submit') el.closest('form').addEventListener('submit', ev => ev.preventDefault(), { once: true });
                el.click();
              }
            } catch {}
            await new Promise(r => setTimeout(r, 50));
            const after = snap();
            if (after.text !== before.text || after.states !== before.states) changed++;
          }
          return {
            brokenLinksCount,
            interactiveTested: tested,
            interactiveChangedDom: changed,
            functionalInteractionRate: tested > 0 ? changed / tested : 0.0
          };
        })()`
      }, sessionId);
      funcRes = evalFunc?.result?.value || {};
    } catch {
      funcRes = { brokenLinksCount: 1, interactiveTested: 1, interactiveChangedDom: 0, functionalInteractionRate: 0.0 };
    }
    const postErrs = cdp.events.filter(e => e.method === 'Runtime.exceptionThrown' || (e.method === 'Runtime.consoleAPICalled' && e.params?.type === 'error')).length;
    probe.brokenLinksCount = funcRes.brokenLinksCount ?? 0;
    probe.interactiveTested = funcRes.interactiveTested ?? 0;
    probe.interactiveChangedDom = funcRes.interactiveChangedDom ?? 0;
    probe.functionalInteractionRate = funcRes.functionalInteractionRate ?? 0.0;
    probe.jsErrorsAfterClick = Math.max(0, postErrs - preErrs);
    const fRender = (probe.wordCount || 0) >= 25 ? 1 : 0;
    const fNoErr = (probe.runtimeExceptions + probe.consoleErrorCount + probe.jsErrorsAfterClick) === 0 ? 1 : 0;
    const fImg = (probe.brokenImages || 0) === 0 ? 1 : 0;
    const fFlow = (!probe.overflowDesktop && !probe.overflowMobile) ? 1 : 0;
    const fHasInt = (probe.interactiveCount || 0) > 0 ? 1 : 0;
    const fWorks = probe.interactiveTested > 0 ? (probe.interactiveChangedDom > 0 && probe.jsErrorsAfterClick === 0 ? 1 : 0) : 0;
    probe.functionalScore = (fRender + fNoErr + fImg + fFlow + fHasInt + fWorks) / 6.0;
    probe.id = item.id;

    await writeFile(join(item.outDir, 'probe.json'), JSON.stringify(probe, null, 2));
  } finally {
    await cdp.send('Target.closeTarget', { targetId }).catch(() => {});
  }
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
  let probed = 0;
  let failed = 0;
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
    cdp.onEvent = (msg) => {
      if (msg.method === 'Page.javascriptDialogOpening' && msg.sessionId) {
        cdp.send('Page.handleJavaScriptDialog', { accept: false }, msg.sessionId).catch(() => {});
      }
    };

    for (const item of items) {
      try {
        await withTimeout(probeOneItem(cdp, item), 25000, item.id);
        probed++;
      } catch (err) {
        failed++;
        console.error(`[PROBE_WARN] ${item.id}: ${err.message}`);
      }
    }
    console.log(JSON.stringify({ probed, failed, total: items.length }));
  } finally {
    if (cdp) cdp.close();
    try { proc.kill(); } catch {}
    await rm(profileDir, { recursive: true, force: true }).catch(() => {});
  }
}

main().catch((err) => { console.error(err); process.exit(1); });
