#!/usr/bin/env node
// A mask PNG (white ink on black) to an SVG mark in a 128 square, centered with a margin.
//   node vectorize.mjs MASK.png OUT.svg [--fill 124] [--alpha 1.2] [--turd 80] [--tolerance 0.5]
// Needs the `potrace` npm package (a JS port) resolvable from this file: `npm i potrace` beside it.
import potrace from 'potrace'
import fs from 'node:fs'
const [src, out] = process.argv.slice(2)
const opt = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? Number(process.argv[i + 1]) : d }
const fill = opt('--fill', 124), alphaMax = opt('--alpha', 1.2), turdSize = opt('--turd', 80)
const optTolerance = opt('--tolerance', 0.5)
potrace.trace(src, { threshold: 128, blackOnWhite: false, turdSize, alphaMax, optCurve: true, optTolerance }, (err, svg) => {
  if (err) throw err
  const d = /d="([^"]+)"/.exec(svg)[1], w = +/width="(\d+)/.exec(svg)[1], h = +/height="(\d+)/.exec(svg)[1]
  const s = fill / Math.max(w, h), ox = (128 - w * s) / 2, oy = (128 - h * s) / 2
  fs.writeFileSync(out, `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><path transform="translate(${ox.toFixed(2)} ${oy.toFixed(2)}) scale(${s.toFixed(5)})" fill-rule="evenodd" d="${d}"/></svg>`)
  console.log(`${out}: ${w}x${h} traced, path ${d.length} chars`)
})
