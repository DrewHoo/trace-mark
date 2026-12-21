---
name: trace-mark
description: Trace a printed logo or emblem from a photo or scan into a one-color SVG. Use when the only artwork is on a physical object, an automatic trace turns lines into dots or blobs, or fine detail disappears at small sizes.
---

# Trace a mark from a scan

Run the commands from the skill directory. See the [README](README.md) for setup and a worked example. Keep intermediate files in a separate working directory.

## Choose the source

1. Inspect the original at full resolution. Count pixels across the emblem itself. A close-up can have more detail than a larger photo of the whole object. If the lines break into dots and a search is appropriate, look for a flat, front-facing scan of the same design in archives, collections or auction listings. Check that the details match before switching sources.
2. Record the source, creator, and terms of use for the image and the design separately. Flag any uncertainty about permission for the intended use before publishing.
3. Crop with about 5% margin on each side. Note the ink and background colors, gaps between strokes, and any border touching the artwork.

## Separate the ink

Choose the channel that best separates the two colors. `dark-on-light` (default) and `light-on-dark` use average RGB brightness. For gold ink on blue, use `gold-on-blue`: `(R + G) / 2 − B` can distinguish colors with nearly identical brightness.

```sh
python scripts/mask.py "$src" "$work/mask.png" --crop 40,60,640,660 \
  --ink gold-on-blue --sheet "$work/options.png"
```

Set `src` to the image path and `work` to an existing output directory. Replace the example crop with left, top, right and bottom coordinates in source pixels. Omit `--crop` for an already cropped image.

Inspect the six masks in reading order. The second is the saved mask. The others vary the threshold (first and third), closing radius (fourth and fifth) or stroke thickness (sixth). Rerun with the chosen settings. Widen the crop if the edge warning points to part of the emblem.

| Symptom | Adjustment |
|---|---|
| Ink breaks up or background texture remains | Lower `--thr` from `0.40` for faint ink. Raise it to reject texture. |
| Halftone dots remain visible | Increase `--blur` from `1.5` gradually. Stop before adjacent lines join. |
| Short breaks in a stroke | Increase `--close` from `2` one pixel at a time. Reduce it if gaps close up. |
| Isolated specks or missing details | Raise `--keep` from `600` to drop larger fragments. Lower it to preserve small disconnected shapes. The first cleanup pass always drops components under 150 pixels. |
| Thin lines disappear at display size | Increase `--fat` (default `9`). Reduce it if parallel strokes merge. Use `--fat 0` to inspect the original widths. |

Pixel settings apply after `--scale` (default `2`, Lanczos). `--keep` measures area. Preserve the printed lines as filled shapes. Use `--fill` only for a silhouette, since it closes enclosed spaces such as the center of a ring.

If the best available crop is still too small to resolve the lines, compare the [optional upscaler](README.md#optional-upscaling) with ordinary resizing. Check any new edges against the original.

## Trace and verify

Once the white ink is continuous and the intended gaps are open, trace the mask:

```sh
node scripts/vectorize.mjs "$work/mask.png" "$work/mark.svg"
node scripts/sheet.mjs "$work/preview.png" "$work/mark.svg"
```

Inspect the preview on both backgrounds. At 128px, compare the details and interior spaces with the source. At 18px, check the outline and proportions. Adjust the mask and retrace if needed. Check the actual display size in the destination when available. Deliver the SVG with the source notes, crop coordinates and final settings.
