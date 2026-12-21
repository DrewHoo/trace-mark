---
name: trace-mark
description: Convert a bitmap of a logo, emblem or line drawing into a one-color vector image (SVG). Use for tracing photos and scans of printed artwork, especially when automatic tracing turns lines into dots or blobs.
---

# Trace a bitmap into a vector image

Run the commands from the skill directory. See the [README](README.md) for setup and a worked example. Keep intermediate files in a separate working directory.

## Choose the source

1. Inspect the original at full resolution. Count pixels across the emblem itself. A close-up can have more detail than a larger photo of the whole object. If the lines break into dots and a search is appropriate, look for a flat, front-facing scan of the same design in archives, collections or auction listings. Check that the details match before switching sources.
2. Crop with about 5% margin on each side. Note the ink and background colors, gaps between strokes, and any border touching the artwork.

## Separate the ink

Choose the channel that best separates the two colors. `dark-on-light` (default) and `light-on-dark` use average RGB brightness. For gold ink on blue, use `gold-on-blue`: `(R + G) / 2 − B` can distinguish colors with nearly identical brightness.

```sh
python scripts/mask.py "$src" "$work/mask.png" --crop 40,60,640,660 \
  --ink gold-on-blue --fat 0 --sheet "$work/options.png"
```

Set `src` to the image path and `work` to an existing output directory. Replace the example crop with left, top, right and bottom coordinates in source pixels. Omit `--crop` for an already cropped image.

Inspect the six masks in reading order. The second is the saved mask. The others vary the threshold (first and third), closing radius (fourth and fifth) or stroke thickness (sixth, when `--fat` is positive). Rerun with the chosen settings. Widen the crop if the edge warning points to part of the emblem.

| Symptom | Adjustment |
|---|---|
| Ink breaks up or background texture remains | Lower `--thr` from `0.40` for faint ink. Raise it to reject texture. |
| Halftone dots remain visible | Increase `--blur` from `1.5` gradually. Stop before adjacent lines join. |
| Short breaks in a stroke | Increase `--close` from `2` one pixel at a time. Reduce it if gaps close up. |
| Isolated specks or missing details | Raise `--keep` from `600` to drop larger fragments. Lower it to preserve small disconnected shapes. The first cleanup pass always drops components under 150 pixels. |
| Thin lines disappear at display size | Increase `--fat` from `0` until the lines hold. Stop before parallel strokes merge. Omitting the flag applies the script’s original icon setting of `9`. |

Pixel settings apply after `--scale` (default `2`, Lanczos). `--keep` measures area. Preserve the printed lines as filled shapes. Use `--fill` only for a silhouette, since it closes enclosed spaces such as the center of a ring.

If the best available crop is still too small to resolve the lines, compare the [optional upscaler](README.md#optional-upscaling) with ordinary resizing. Check any new edges against the original.

## Trace and verify

Once the white ink is continuous and the intended gaps are open, trace the mask:

```sh
node scripts/vectorize.mjs "$work/mask.png" "$work/mark.svg"
```

The 128-unit SVG viewBox defines coordinates. The artwork scales to any size. Compare the trace with the source at the intended output size. If the use is unspecified, preserve the original line weights and gaps.

- **Print or large display:** inspect curves at high zoom for bumps from paper texture or JPEG noise. Check fine gaps at the intended physical size for print.
- **Icons:** check the outline and legibility at the smallest size in use. `node scripts/sheet.mjs "$work/preview.png" "$work/mark.svg"` previews two example sizes (128px and 18px) on light and dark backgrounds. If thicker lines help only at small sizes, keep a separate icon version.
