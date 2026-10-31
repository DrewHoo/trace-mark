---
name: trace-mark
description: Turn a photo or scan of a printed emblem (a matchbook, a program cover, a patch, a decal) into a clean one-color SVG mark that holds at 128px and 18px. Use when a team, club or unit has no logo file and only period material exists, when a scan traces as a blob or a cloud of dots, or when Drew says "trace this", "make a mark from this scan" or "get a logo out of this photo". Covers finding a better source, separating the ink from the field by color, the upscaler for a small scan, line drawing vs silhouette, and the sizes to check.
---

# Trace a mark from a scan

A printed emblem on a scanned object is a line drawing in one ink on a field. The mark we want is that ink, clean, in a 128px square, as filled SVG shapes (strokes drawn as thin fills, so one file tints to any color). Built 2026-10-30 on the Iowa Pre-Flight Seahawks, a gold line drawing on a blue matchbook: `examples/seahawk-and-wings.png` is the result, `examples/iowa-pre-flight-matchbook.jpg` the source.

Two facts drive every step. **Separate by color, never by brightness.** Gold on blue is far apart on a color axis and close in grey; a grey threshold is why the lines came out as dots. **The source decides the ceiling.** A 500px scan gives a smudge; the same matchbook at 3,500px gave every feather. Spend the first ten minutes hunting for a bigger source before touching a threshold.

## Steps

1. **Hunt for the biggest source.** Search the item's name with "matchbook", "program", "patch", "pennant", "decal" across eBay (`i.ebayimg.com/.../s-l1600.jpg` is the large file), WorthPoint, local-history blogs, university digital collections, Wikimedia Commons. A subagent does this well: give it the emblem's description and ask for the top five by pixel size with URLs. Done when you have the largest flat, frontal photo you can find, saved under a fresh folder in the scratchpad, or you've confirmed the small one is all there is.
2. **Settle the license before tracing.** The emblem's design and the object's copyright are separate from a modern photo of it. A U.S. government design (a Navy school, an Army post) is public domain whatever photo it comes from; a school's or company's emblem is theirs, used here to name the team the way every mark on a site does. Write the provenance down now, where the mark will live (PUN: `sports/<sport>/logos/hand/sources.json`).
3. **Crop with a margin, then look.** Take the emblem with 5% of air on every side and view it. Note the ink's color, the field's color, and anything touching the emblem (a rope border, a fold, foil specks).
4. **Small scan only: upscale 4x with the model.** Under about 1,000px across the emblem, run `scripts/upscale.py` (Real-ESRGAN, model 4 = x4plus-anime, GPU, about a second). It turns halftone dots back into strokes; Lanczos doesn't. Skip it when the source is already large.
5. **Make the ink mask with a sheet.** `scripts/mask.py SRC out.png --crop L,T,R,B --ink gold-on-blue --sheet sheet.png`, then view the sheet and pick: the ink continuous, the gaps between strokes still open, no field texture. Move `--thr` first (down keeps faint strokes, up drops texture), then `--close` (joins broken strokes; past 2 it merges neighbouring feathers), then `--keep` (drops border fragments and specks by size; the emblem is the big component). The script says when ink touches the crop edge: widen the crop, don't trim the mark. Done when the mask alone reads as the emblem.
6. **Choose line drawing or silhouette.** The line drawing (default) is the emblem as printed and is what reads as *the* mark. `--fill` makes a silhouette: use it only when the printed art is already a solid shape or the lines are hopeless. Never skeletonize to centerlines: the body of a bird becomes loops.
7. **Fatten for 128px.** Strokes that are 2px wide in a 3,000px mask vanish at 128px. `--fat 9` on a 3,000px-wide mask gives about 1.5px strokes at 128; scale it with the mask's width. Check at 64px too: a mark on a team page is 64px.
8. **Vectorize.** `node scripts/vectorize.mjs out.png mark.svg` (potrace, filled shapes, evenodd, centered in a 128 box). Then `node scripts/sheet.mjs sheet.png mark.svg` and view it: 128px and 18px, gold on the dark page and navy on the light. Done when 128px is a drawing you'd put on a shirt and 18px is a shape the right width, which is all 18px can be.
9. **Install and record.** Put the SVG where the site's marks come from, run its build step, and write the source URL, the photo's owner, the design's license and the settings used beside it. The mark is done when it renders in the site's own pipeline, not when the sheet looks good.

## Knobs, and what moved them

| knob | default | what it does | the Seahawk |
|---|---|---|---|
| `--ink` | dark-on-light | the ink channel: gold-on-blue is (R+G)/2 − B; light-on-dark is brightness; dark-on-light its inverse | gold-on-blue |
| `--scale` | 2 | Lanczos upscale before everything, room for the morphology | 2 on the 3,500px photo, 6 on the 527px scan |
| `--blur` | 1.5 | Gaussian sigma, blurs halftone into strokes | 1.5; 1.0 on the small scan |
| `--thr` | 0.40 | the ink threshold on the normalized channel | 0.40 |
| `--close` | 2 | closing radius, joins broken strokes | 2; 1 on the small scan |
| `--keep` | 600 | drop components smaller than this (specks, rope) | 600 hawk, 12000 wings (rope knots at the tips) |
| `--fat` | 9 | stroke fattening for 128px | 9 hawk, 3 wings (the shield's stripes merged at 9) |
| `--fill` | off | silhouette instead of lines | off |

## What didn't work

- Grey luminance threshold: dots. The color axis fixed it before anything else.
- Hysteresis thresholding and a bilateral filter: blobbier than a plain threshold on this material; the feather gaps filled in.
- Ridge filters (`sato`): fire on JPEG block edges as hard as on strokes.
- Skeletonize, prune, re-ink: clean strokes on the wings, loops for the body. A line drawing's body isn't a graph.
- Cutting the interior strokes out of a silhouette ("engraving"): blotchy at every setting.
- Potrace on the raw threshold: it traces the halftone. Close and fatten first.

## Dependencies

Python with Pillow, numpy, scipy, scikit-image (all on this Mac). `potrace` (the npm JS port) and `sharp` for the scripts: `npm install` in this folder (`package.json` lists them; `node_modules` is ignored). The upscaler: `uv venv sr && uv pip install --python sr/bin/python realesrgan-ncnn-py pillow`, run with `sr/bin/python scripts/upscale.py`.
