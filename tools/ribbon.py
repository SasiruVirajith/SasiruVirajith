"""Render the portfolio's hero ribbon for the static and animated README banners.

Both themes follow the wave in the portfolio's WebGL shader (src/lib/heroRibbonWave.js).
The light theme uses the site's recolouring. The dark artwork has its own lighting.
Needs: pip install numpy pillow
"""
import io
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ART = Path(__file__).resolve().parent / "art"
RIBBONS = {
    "light": ART / "hero-cobalt-satin.webp",
    "dark": ART / "hero-cobalt-satin-dark.webp",
}


def _hex(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def _smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def _light_palette(s):
    # Cobalt lives in the folds, the broad face catches neutral light.
    blue = _smooth(0.06, 0.36, s[..., 2] - np.minimum(s[..., 0], s[..., 1]))[..., None]
    lum = np.array([0.2126, 0.7152, 0.0722])
    light = (s @ lum)[..., None]
    deep, cobalt = _hex("#0d1080"), _hex("#2b36ff")
    pigment = deep + (cobalt - deep) * _smooth(0.05, 0.32, light)
    coverage = (1 - _smooth(0.16, 0.78, light)) ** 1.3
    paper = _hex("#e6e8ee")
    fabric = paper + (pigment - paper) * coverage
    neutral = light + (paper - paper @ lum)
    return neutral + (fabric - neutral) * blue


@lru_cache(maxsize=2)
def _source(width, height, theme):
    with Image.open(RIBBONS[theme]) as art:
        return np.asarray(art.convert("RGB").resize((width, height), Image.LANCZOS), dtype=np.float64) / 255


@lru_cache(maxsize=2)
def _surface(width, height):
    # The wave, in the shader's coordinates (uv.y = 0 at the bottom).
    ys, xs = np.ogrid[0:height, 0:width]
    u, v = (xs + 0.5) / width, 1 - (ys + 0.5) / height
    # The site softens the broad surface and the far edge, keeping the near creases crisp.
    mask = np.zeros((height, width))
    for cx, cy, rx, ry in ((0.43, 0.39, 0.27, 0.33), (0.97, 0.12, 0.14, 0.22)):
        d = np.sqrt(((xs / width - cx) / rx) ** 2 + ((ys / height - cy) / ry) ** 2)
        mask = np.maximum(mask, 1 - _smooth(0.2, 0.85, d))
    return u, v, Image.fromarray((mask * 255).astype(np.uint8))


def render(width, height, theme, time=1.6, *, loop=False):
    src = _source(width, height, theme)
    u, v, mask = _surface(width, height)
    phase = u * 7.0 - time * 0.72
    envelope = np.sin(v * np.pi)
    # Close three smaller ripples over two main waves, keeping the still at t=1.6.
    ripple = phase * 1.6 + v * 2.0
    if loop:
        ripple += (time - 1.6) * 0.72 * 0.1
    pv = v + (np.sin(phase) * 0.048 + np.sin(ripple) * 0.012) * envelope
    pu = u + np.sin(phase + pv * 3.0) * 0.004 * np.sin(u * np.pi)
    sx = np.clip(pu * width - 0.5, 0, width - 1)
    sy = np.clip((1 - pv) * height - 0.5, 0, height - 1)
    x0, y0 = np.floor(sx).astype(int), np.floor(sy).astype(int)
    x1, y1 = np.minimum(x0 + 1, width - 1), np.minimum(y0 + 1, height - 1)
    fx, fy = (sx - x0)[..., None], (sy - y0)[..., None]
    s = (src[y0, x0] * (1 - fx) * (1 - fy) + src[y0, x1] * fx * (1 - fy)
         + src[y1, x0] * (1 - fx) * fy + src[y1, x1] * fx * fy)

    out = _light_palette(s) if theme == "light" else s
    img = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    soft = img.filter(ImageFilter.GaussianBlur(radius=width / 140))
    return Image.composite(soft, img, mask)


def jpeg(img, quality=88):
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=quality, optimize=True, progressive=True, subsampling=0)
    return buf.getvalue()


if __name__ == "__main__":
    for theme in ("light", "dark"):
        render(1600, 667, theme).save(Path(__file__).resolve().parent.parent / f".preview/ribbon-{theme}.png")
