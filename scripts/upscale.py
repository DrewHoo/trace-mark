#!/usr/bin/env python3
"""Try a 4x Real-ESRGAN upscale before masking a small scan.

    upscale.py SRC OUT.png [--crop L,T,R,B] [--model 4]

In realesrgan-ncnn-py 2.0.0, model 4 is x4plus and 3 is x4plus-anime.
Requires Pillow and a compatible GPU at index 0. See README.md for setup.
"""
import argparse
from PIL import Image
from realesrgan_ncnn_py import Realesrgan
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--crop'); ap.add_argument('--model', type=int, default=4)
a = ap.parse_args()
img = Image.open(a.src).convert('RGB')
if a.crop: img = img.crop(tuple(int(x) for x in a.crop.split(',')))
out = Realesrgan(gpuid=0, model=a.model).process_pil(img)
out.save(a.out)
print(a.out, out.size)
