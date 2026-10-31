#!/usr/bin/env node
// The mark as the page will show it: each SVG at 128px and 18px, tinted, on a dark field and a light one.
//   node sheet.mjs OUT.png a.svg [b.svg ...]
// Needs `sharp` resolvable from this file.
import sharp from 'sharp'
import fs from 'node:fs'
const [out, ...files] = process.argv.slice(2)
const T = 128, s = 18, P = 14
const comps = []; let x = P
for (const f of files) for (const [tint, bg] of [['#d8b45a', '#282127'], ['#ffffff', '#282127'], ['#1f2a44', '#ffffff']]) {
  const png = await sharp(fs.readFileSync(f), { density: 300 }).resize(512, 512, { fit: 'inside' }).png().toBuffer()
  const { data, info } = await sharp(png).ensureAlpha().raw().toBuffer({ resolveWithObject: true })
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(tint.slice(i, i + 2), 16))
  for (let i = 0; i < data.length; i += 4) { data[i] = r; data[i + 1] = g; data[i + 2] = b }
  const col = await sharp(data, { raw: { width: info.width, height: info.height, channels: 4 } }).png().toBuffer()
  comps.push({ input: { create: { width: T + P, height: T + s + 3 * P, channels: 4, background: bg } }, left: x - P / 2, top: 0 })
  comps.push({ input: await sharp(col).resize(T, T, { fit: 'contain', background: { r: 0, g: 0, b: 0, alpha: 0 } }).toBuffer(), left: x, top: P })
  comps.push({ input: await sharp(col).resize(s, s, { fit: 'contain', background: { r: 0, g: 0, b: 0, alpha: 0 } }).toBuffer(), left: x + (T - s) / 2, top: T + 2 * P })
  x += T + P
}
await sharp({ create: { width: x, height: T + s + 3 * P, channels: 4, background: '#888' } }).composite(comps).png().toFile(out)
console.log(out)
