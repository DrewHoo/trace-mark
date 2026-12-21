# trace-mark

`trace-mark` turns a bitmap into a one-color vector image (SVG). You can trace a logo or line drawing from a photo of the object it was printed on.

<picture>
  <source media="(max-width: 600px)" srcset="examples/matchbook-stacked.jpg">
  <img src="examples/matchbook-comparison.jpg" width="100%" alt="Before: a gold bird perched on a propeller on a blue matchbook. After: the traced SVG rendered in gold on charcoal.">
</picture>

**Before:** [1940s Iowa Pre-Flight Seahawks matchbook](examples/iowa-pre-flight-matchbook.jpg), photographed in the [Our Iowa Heritage collection](https://ouriowaheritage.com/our-iowa-heritage-hawkeyes-take-the-field/899-navypreflight/). **After:** [the traced SVG](examples/seahawk.svg) in gold on charcoal.

The trick was to separate the gold ink from the blue paper by color. Subtracting blue from the average of red and green makes the faint lines stand out. Potrace follows their edges once the gaps in the ink are closed.

## Setup

For use with an agent, put this repository in its skills directory under `trace-mark`. The agent instructions are in [SKILL.md](SKILL.md). Run these commands from the repository root with Python 3.10–3.13 and Node.js 20.9 or newer:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install Pillow numpy scipy 'scikit-image>=0.25,<0.26'
npm install
```

## Trace the matchbook

You can run the scripts directly. These settings reproduce the bird above:

```sh
work=$(mktemp -d)
python scripts/mask.py examples/iowa-pre-flight-matchbook.jpg "$work/mask.png" \
  --crop 1060,1070,2720,1830 --ink gold-on-blue --fat 9
node scripts/vectorize.mjs "$work/mask.png" "$work/seahawk.svg" \
  --alpha 1 --turd 60 --tolerance 0.3
echo "$work"
```

The original use was a small icon, so `--fat 9` thickens the lines. For a large print or a faithful copy, try `--fat 0` first. The SVG’s 128-unit coordinate system scales to any output size.

## Compare settings

<img src="examples/scan.jpg" width="188" alt="Simulated scan of a gold sun and waves on blue"> <img src="examples/preview.png" width="440" alt="Traced sun and waves at 128 and 18 pixels on dark and light backgrounds">

In this synthetic scan the two colors have the same average RGB brightness. A brightness threshold mostly picks up JPEG noise.

```sh
work=$(mktemp -d)
python scripts/mask.py examples/scan.jpg "$work/mask.png" \
  --ink gold-on-blue --fat 3 --sheet "$work/options.png"
node scripts/vectorize.mjs "$work/mask.png" "$work/mark.svg"
node scripts/sheet.mjs "$work/preview.png" "$work/mark.svg"
echo "$work"
```

Open `options.png` in the printed directory to compare six masks. The second mask produces `mark.svg`. The optional `preview.png` shows three colors at two example icon sizes (128px and 18px). See [the tuning guide](SKILL.md#separate-the-ink) for other scans.

## Optional upscaling

Compare the [small scan](examples/iowa-pre-flight-matchbook-small.jpg) from [Scharch](https://www.scharch.org/Ed_Scharch/05-npfs-iowa.htm) with the [upscaled crop](examples/small-scan-upscaled.png). The larger source photo above captured about six times as many pixels across the bird.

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

[MIT + NO CLAUDE (MITNC-1.0)](LICENSE) covers the skill, scripts and synthetic example. The historical matchbook images and their derivatives are excluded.
