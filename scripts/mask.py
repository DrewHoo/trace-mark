#!/usr/bin/env python3
"""The ink of a printed emblem as a clean mask, from a photo or scan.

    mask.py SRC OUT.png --crop L,T,R,B --ink gold-on-blue|dark-on-light|light-on-dark
            [--scale 2] [--blur 1.5] [--thr 0.40] [--close 2] [--keep 600] [--fat 9] [--median 5]
            [--fill] [--sheet SHEET.png]

Separates the ink from the field by color (the ink channel), upscales, blurs the
halftone together, thresholds, closes the strokes, drops components under
--keep pixels (foil specks, border fragments), fattens the strokes by --fat so
they hold at 128px, smooths the edge, and writes white ink on black. --fill
fills every enclosed region first: a silhouette instead of the line drawing.
--sheet writes six settings around the chosen ones, to pick from by eye.
Needs Pillow, numpy, scipy and scikit-image.
"""
import argparse
from PIL import Image
import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import remove_small_objects, binary_closing, binary_opening, binary_dilation, disk

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--crop', help='L,T,R,B in source pixels, with a margin')
ap.add_argument('--ink', default='dark-on-light', choices=['gold-on-blue', 'dark-on-light', 'light-on-dark'])
ap.add_argument('--scale', type=int, default=2)
ap.add_argument('--blur', type=float, default=1.5)
ap.add_argument('--thr', type=float, default=0.40)
ap.add_argument('--close', type=int, default=2)
ap.add_argument('--keep', type=int, default=600)
ap.add_argument('--fat', type=int, default=9)
ap.add_argument('--median', type=int, default=5)
ap.add_argument('--fill', action='store_true')
ap.add_argument('--sheet')
a = ap.parse_args()

img = Image.open(a.src).convert('RGB')
if a.crop: img = img.crop(tuple(int(x) for x in a.crop.split(',')))
if a.scale > 1: img = img.resize((img.width * a.scale, img.height * a.scale), Image.LANCZOS)
px = np.asarray(img).astype(float)
r, g, b = px[..., 0], px[..., 1], px[..., 2]
if a.ink == 'gold-on-blue': ch = (r + g) / 2 - b
elif a.ink == 'light-on-dark': ch = (r + g + b) / 3
else: ch = 255 - (r + g + b) / 3
lo, hi = np.percentile(ch, 0.5), np.percentile(ch, 99.8)
ch = np.clip((ch - lo) / (hi - lo), 0, 1)

def mask(thr, close, fat):
    s = ndi.gaussian_filter(ch, a.blur) if a.blur else ch
    m = s > thr
    m = remove_small_objects(m, 150)
    if close: m = binary_closing(m, disk(close))
    m = binary_opening(m, disk(1))
    lab, n = ndi.label(m)
    if n:
        sizes = ndi.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz >= a.keep])
    if a.fill: m = ndi.binary_fill_holes(binary_dilation(m, disk(3)))
    if fat: m = binary_dilation(m, disk(fat))
    if a.median > 1: m = ndi.median_filter(m, size=a.median)
    return m

m = mask(a.thr, a.close, a.fat)
Image.fromarray((m * 255).astype('uint8')).save(a.out)
edge = int(m[:, :20].sum() + m[:, -20:].sum() + m[:20, :].sum() + m[-20:, :].sum())
print(f'{a.out}: {m.shape[1]}x{m.shape[0]}, {int(m.sum())} px of ink' + (f'; {edge} px touch the crop edge: widen the crop' if edge else ''))
if a.sheet:
    tries = [(a.thr - 0.06, a.close, a.fat), (a.thr, a.close, a.fat), (a.thr + 0.06, a.close, a.fat), (a.thr, max(0, a.close - 1), a.fat), (a.thr, a.close + 1, a.fat), (a.thr, a.close, max(0, a.fat - 3))]
    w = 640; h = int(w * m.shape[0] / m.shape[1])
    sheet = Image.new('L', (w * 2 + 30, h * 3 + 40), 128)
    for i, t in enumerate(tries):
        sheet.paste(Image.fromarray((mask(*t) * 255).astype('uint8')).resize((w, h), Image.LANCZOS), (10 + (i % 2) * (w + 10), 10 + (i // 2) * (h + 10)))
    sheet.save(a.sheet)
    print('sheet, left to right, top to bottom: thr-0.06, thr, thr+0.06, close-1, close+1, fat-3 ->', a.sheet)
