#!/usr/bin/env python3
"""Upscale a small scan 4x with Real-ESRGAN before masking: halftone dots become lines again.

    upscale.py SRC OUT.png [--crop L,T,R,B] [--model 4]

Model 4 is realesrgan-x4plus-anime, the one for line art; 3 is x4plus (photos).
Runs on the GPU through ncnn, about a second for a 500px crop. Needs the
realesrgan-ncnn-py package: `uv venv sr && uv pip install --python sr/bin/python realesrgan-ncnn-py pillow`.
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
