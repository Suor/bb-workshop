#!/usr/bin/env python3
"""Finishes art shrunk to its size in the game, each step by its env knob.

Usage: finish.py <art.png> [out.png]   in place without out.png
  env: BOX=WxH   first cut the art off its #00d000 background and shrink it into the box:
                 for sprites, the compose_*.sh do it themselves
       SHARPEN   unsharp mask percent after BOX (default 120)
       REF       a crop of vanilla art, without its frame: the art's lightness is stretched to
                 its range
       DYE=1     take REF's colours too, by lightness. For a REF of one material
       OUTLINE=1 a dark 1 px outline and a soft shadow down-right, the image grows by 2 px each side
"""
import os, sys

import numpy as np
from PIL import Image, ImageFilter

DARK = (28, 22, 16)


def knob(name):
    value = os.environ.get(name, "")
    return "" if value == "0" else value


def load(path):
    return np.asarray(Image.open(path).convert("RGBA")).astype(float)


def image(arr):
    return Image.fromarray(arr.clip(0, 255).astype("uint8"))


def luma(arr):
    return arr[..., :3] @ [0.3, 0.59, 0.11]


def shrink(art, box, sharpen):
    rgb, top = art[..., :3].copy(), np.maximum(art[..., 0], art[..., 2])
    green = rgb[..., 1] - top
    rgb[..., 1] = np.minimum(rgb[..., 1], top)
    img = image(np.dstack([rgb, np.clip(1 - (green - 40) / 60, 0, 1) * art[..., 3]]))
    img = img.crop(img.getbbox())
    k = min(box[0] / img.width, box[1] / img.height)
    size = (max(1, round(img.width * k)), max(1, round(img.height * k)))
    img = img.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
    return np.asarray(img.filter(ImageFilter.UnsharpMask(1, sharpen, 0))).astype(float)


def stretch(art, ref):
    lum = luma(art)
    lo, hi = np.percentile(lum[art[..., 3] > 128], [5, 95])
    to_lo, to_hi = np.percentile(luma(ref)[ref[..., 3] > 128], [5, 95])
    want = np.clip(to_lo + (lum - lo) * (to_hi - to_lo) / max(hi - lo, 1), 0, 255)
    art[..., :3] *= (want / np.maximum(lum, 1))[..., None]


def outline(art):
    art = np.pad(art, ((2, 2), (2, 2), (0, 0)))
    edge = np.asarray(image(art[..., 3]).filter(ImageFilter.MaxFilter(3))).astype(float)
    under = np.maximum(edge, np.roll(edge, (1, 1), axis=(0, 1)) * 0.6)
    k = art[..., 3:] / 255
    art[..., :3] = art[..., :3] * k + DARK * (1 - k)
    art[..., 3] += under * (1 - k[..., 0])
    return art


def dye(art, ref):
    solid = ref[ref[..., 3] > 250]
    bins = (luma(solid) // 8).astype(int)
    known = np.unique(bins)
    means = np.array([solid[bins == b, :3].mean(axis=0) for b in known])
    lum = luma(art).clip(0, 255).astype(int)
    for c in range(3):
        art[..., c] = np.interp(lum, known * 8 + 4, means[:, c])


def main():
    src, out = sys.argv[1], sys.argv[-1]
    art = load(src)
    if knob("DYE") and not knob("REF"):
        sys.exit("DYE needs REF")
    if knob("BOX"):
        art = shrink(art, [int(n) for n in knob("BOX").split("x")], int(knob("SHARPEN") or 120))
    ref = load(knob("REF")) if knob("REF") else None
    if ref is not None:
        stretch(art, ref)
    if knob("OUTLINE"):
        art = outline(art)
    if knob("DYE"):
        dye(art, ref)
    image(art).save(out)


if __name__ == "__main__":
    main()
