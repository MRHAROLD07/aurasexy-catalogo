#!/usr/bin/env node
/*
 * Exporta SVG para PNG pronto para estamparia ou redes sociais.
 *
 *   node exportar_png.js arquivo.svg [mais.svg ...] [--dpi 150] [--saida pasta/] [--transparente]
 *
 * - SVG com largura em mm/cm/in (moldes, arquivos de produção): calcula os pixels pelo
 *   tamanho real e grava o DPI no PNG (chunk pHYs), então o RIP/Photoshop abre no
 *   tamanho certo. Padrão: 150 dpi (sublimação). Use --dpi 300 para DTF/DTG.
 * - SVG com largura em px (mockups, posts): exporta no tamanho em px (x --escala, padrão 1).
 * - --transparente: fundo transparente (DTF/DTG). Sem isso, fundo branco.
 *
 * Requer o pacote "playwright" do Node com Chromium.
 */
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const args = process.argv.slice(2);
const opt = { dpi: 150, escala: 1, saida: null, transparente: false };
const arquivos = [];
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === '--dpi') opt.dpi = parseFloat(args[++i]);
  else if (a === '--escala') opt.escala = parseFloat(args[++i]);
  else if (a === '--saida') opt.saida = args[++i];
  else if (a === '--transparente') opt.transparente = true;
  else arquivos.push(a);
}
if (!arquivos.length) {
  console.error('Uso: node exportar_png.js arquivo.svg [--dpi 150] [--saida pasta/] [--transparente]');
  process.exit(1);
}

const MM = { mm: 1, cm: 10, in: 25.4, px: null, '': null };
function medida(v) {
  const m = /^\s*([\d.]+)\s*(mm|cm|in|px)?\s*$/.exec(v || '');
  if (!m) return null;
  return { n: parseFloat(m[1]), u: m[2] || '' };
}

// grava o DPI no PNG (pHYs) para o arquivo abrir no tamanho físico certo
const CRC_T = (() => { const t = []; for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
function crc32(buf) { let c = 0xffffffff; for (const b of buf) c = CRC_T[(c ^ b) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }
function comDPI(png, dpi) {
  const ppm = Math.round(dpi / 0.0254);
  const data = Buffer.alloc(9); data.writeUInt32BE(ppm, 0); data.writeUInt32BE(ppm, 4); data[8] = 1;
  const tipo = Buffer.from('pHYs');
  const chunk = Buffer.alloc(21);
  chunk.writeUInt32BE(9, 0); tipo.copy(chunk, 4); data.copy(chunk, 8);
  chunk.writeUInt32BE(crc32(Buffer.concat([tipo, data])), 17);
  const fimIHDR = 8 + 25; // assinatura + IHDR
  return Buffer.concat([png.subarray(0, fimIHDR), chunk, png.subarray(fimIHDR)]);
}

(async () => {
  const { chromium } = require('playwright');
  const browser = await chromium.launch();
  for (const arq of arquivos) {
    const svg = fs.readFileSync(arq, 'utf8');
    const raiz = /<svg\b[^>]*>/.exec(svg)[0];
    const w = medida((/\swidth="([^"]+)"/.exec(raiz) || [])[1]);
    const h = medida((/\sheight="([^"]+)"/.exec(raiz) || [])[1]);
    if (!w || !h) { console.error(`${arq}: o <svg> precisa de width e height`); continue; }
    let pw, ph, dpi = null;
    if (MM[w.u]) {
      dpi = opt.dpi;
      pw = Math.round(w.n * MM[w.u] / 25.4 * dpi);
      ph = Math.round(h.n * MM[h.u] / 25.4 * dpi);
    } else {
      pw = Math.round(w.n * opt.escala); ph = Math.round(h.n * opt.escala);
    }
    if (pw > 16000 || ph > 16000) {
      console.error(`${arq}: ${pw}x${ph}px passa do limite do navegador (16000). Reduza o --dpi ou exporte por peça.`);
      continue;
    }
    const svgPx = svg.replace(raiz, raiz.replace(/\swidth="[^"]+"/, ` width="${pw}"`).replace(/\sheight="[^"]+"/, ` height="${ph}"`));
    const page = await browser.newPage({ viewport: { width: pw, height: ph } });
    const fundo = opt.transparente ? 'transparent' : '#ffffff';
    await page.setContent(`<!doctype html><html><body style="margin:0;background:${fundo}">${svgPx}</body></html>`, { waitUntil: 'load' });
    await page.waitForTimeout(300);
    let png = await page.screenshot({ clip: { x: 0, y: 0, width: pw, height: ph }, omitBackground: opt.transparente });
    await page.close();
    if (dpi) png = comDPI(png, dpi);
    const destino = path.join(opt.saida || path.dirname(arq), path.basename(arq).replace(/\.svg$/i, '.png'));
    fs.mkdirSync(path.dirname(destino), { recursive: true });
    fs.writeFileSync(destino, png);
    console.log(`${destino}  ${pw}x${ph}px${dpi ? ` @ ${dpi} dpi (${(pw / dpi * 2.54).toFixed(1)} x ${(ph / dpi * 2.54).toFixed(1)} cm)` : ''}`);
  }
  await browser.close();
})().catch(e => { console.error(e.message); process.exit(1); });
