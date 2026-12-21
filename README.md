# trace-mark

You can turn a bitmap of a printed logo into a one-color vector image (SVG), even if all you have is a photo of the object it was printed on. `trace-mark` is an agent skill, and you can also run the scripts directly.

<img src="examples/scan.jpg" width="188" alt="Simulated scan of a gold sun and waves on blue"> <img src="examples/preview.png" width="440" alt="Traced sun and waves at 128 and 18 pixels on dark and light backgrounds">

The example uses a synthetic scan. The gold and blue have the same average RGB brightness, so a brightness threshold mostly picks up JPEG noise. Subtracting blue from the average of red and green isolates the ink. The tracer then follows the edges of the cleaned lines.

## Setup

For use with an agent, put this repository in its skills directory under `trace-mark`. The agent instructions are in [SKILL.md](SKILL.md). Run these commands from the repository root with Python 3.10–3.13 and Node.js 20.9 or newer:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install Pillow numpy scipy 'scikit-image>=0.25,<0.26'
npm install
```

## Try the example

```sh
work=$(mktemp -d)
python scripts/mask.py examples/scan.jpg "$work/mask.png" \
  --ink gold-on-blue --fat 3 --sheet "$work/options.png"
node scripts/vectorize.mjs "$work/mask.png" "$work/mark.svg"
node scripts/sheet.mjs "$work/preview.png" "$work/mark.svg"
echo "$work"
```

Open `options.png` in the printed directory to compare six masks. The second mask produces `mark.svg`. `preview.png` shows the same SVG in three colors. See [the tuning guide](SKILL.md#separate-the-ink) for other scans.

## Optional upscaling

For small crops, try Real-ESRGAN on a compatible GPU. The script uses GPU 0. With `realesrgan-ncnn-py` 2.0.0, the default model (`4`) is x4plus. Use `--model 3` for x4plus-anime.

```sh
python -m pip install realesrgan-ncnn-py==2.0.0
python scripts/upscale.py crop.jpg "$work/upscaled.png" --model 3
```

Compare masks made from the original crop at `--scale 4` and the upscaled image at `--scale 1`. The model can join broken strokes, but it can also invent detail.

## Prior art

- Peter Selinger’s [Potrace](https://potrace.sourceforge.net/potrace.pdf) converts a binary bitmap into smooth outlines. This skill uses the [JavaScript port](https://github.com/tooolbox/node-potrace).
- The mask uses [SciPy](https://docs.scipy.org/doc/scipy/reference/ndimage.html) and [scikit-image](https://scikit-image.org/docs/stable/api/skimage.morphology.html) for filtering and morphological operations such as closing gaps and thickening strokes.
- The optional upscaler runs Xintao Wang and collaborators’ [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) through [realesrgan-ncnn-py](https://github.com/Final2x/realesrgan-ncnn-py).

## License

[MIT + NO CLAUDE (MITNC-1.0)](LICENSE)
