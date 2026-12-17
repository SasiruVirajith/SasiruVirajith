"""Build looping README banners from the two hero SVGs and their satin artwork.

After tools/build_assets.py, run python tools/build_hero_gifs.py.
Needs: pip install numpy pillow scipy playwright && playwright install chromium
"""
import base64
import io
import math
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import GifImagePlugin, Image
from playwright.sync_api import sync_playwright
from scipy.spatial import cKDTree

import ribbon

ASSETS = Path(__file__).resolve().parent.parent / "assets"
PERIOD = 4 * math.pi / 0.72
DELAY = 50  # ms, exactly representable in GIF centiseconds
COUNT = round(PERIOD * 1000 / DELAY)
SCALE = 0.8  # 960 x 400, slightly wider than the GitHub profile column


def raster(page, svg):
    """Let Chromium lay out the embedded fonts and apply the SVG masks."""
    png = page.evaluate("""async ([svg, scale]) => {
        const img = new Image();
        img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
        await img.decode();
        const canvas = document.createElement('canvas');
        canvas.width = img.width * scale;
        canvas.height = img.height * scale;
        canvas.getContext('2d').drawImage(img, 0, 0, canvas.width, canvas.height);
        return canvas.toDataURL().split(',')[1];
    }""", [svg, SCALE])
    return Image.open(io.BytesIO(base64.b64decode(png))).convert("RGBA")


def banner(page, theme):
    svg = (ASSETS / f"hero-{theme}.svg").read_text(encoding="utf-8")
    # Two solid fills isolate the ribbon's contribution, including the fade,
    # rounded corners, border and overlapping type. Only the fabric changes.
    image = re.search(r'<image [^>]+/>', svg).group()
    rect = re.sub(r'<image href="[^"]+"', '<rect fill="black"', image)
    x, y, w, h = (round(int(re.search(fr' {key}="(-?\d+)"', rect)[1]) * SCALE)
                  for key in ("x", "y", "width", "height"))
    black = raster(page, svg.replace(image, rect))
    white = raster(page, svg.replace(image, rect.replace("black", "white")))
    mask = white.getchannel("R")
    mask = Image.fromarray(np.asarray(mask) - np.asarray(black.getchannel("R")))
    alpha = black.getchannel("A")
    base = black.convert("RGB")
    blank = Image.new("RGB", base.size)
    black_bg = Image.new("RGB", base.size)

    def frame(i):
        t = 1.6 + PERIOD * i / COUNT
        art = ribbon.render(w, h, theme, t, loop=True)
        blank.paste(art, (x, y))
        lit = Image.composite(blank, black_bg, mask)
        return Image.fromarray(np.asarray(base) + np.asarray(lit))

    return frame, np.asarray(alpha) < 128, mask.getbbox()[3]


def common_palette(samples):
    # Balance frequent tones against small, bright creases, then refine the
    # palette on unique RGB values instead of processing every pixel again.
    rgb, freq = np.unique(samples.reshape(-1, 3), axis=0, return_counts=True)
    weights = np.sqrt(freq)
    sample = Image.fromarray(samples)
    initial = sample.quantize(128).getpalette()[:128 * 3]
    initial += sample.quantize(127, method=Image.Quantize.MAXCOVERAGE).getpalette()[:127 * 3]
    centers = np.array(initial, dtype=float).reshape(-1, 3)
    for _ in range(12):
        labels = cKDTree(centers).query(rgb)[1]
        totals = np.bincount(labels, weights, minlength=255)
        for channel in range(3):
            sums = np.bincount(labels, weights * rgb[:, channel], minlength=255)
            np.divide(sums, totals, out=centers[:, channel], where=totals > 0)
    return centers.round().astype(np.uint8).ravel().tolist()


def save_loop(path, palette, first, first_rgb, last, body):
    # Across the loop boundary, retain nearly identical colours just as we
    # do between consecutive frames. Otherwise quiet areas shimmer on reset.
    colors = np.array(palette, dtype=np.int16).reshape(-1, 3)
    top = first[:len(last)]
    hold = np.abs(first_rgb[:len(last)] - colors[last]).max(axis=2) <= 3
    top[hold & (top != 255)] = last[hold & (top != 255)]
    image = Image.fromarray(first)
    image.putpalette(palette + [0, 0, 0])
    with path.open("wb") as out:
        out.writelines(GifImagePlugin.getheader(image, info={"loop": 0})[0])
        out.writelines(GifImagePlugin.getdata(image, duration=DELAY, transparency=255, disposal=1))
        out.write(body)
        out.write(b";")


def encode(path, frame, outside, bottom):
    # Use one palette throughout. Cache nearest colours by packed RGB so we
    # retain subtle gradients without animated dithering or palette flicker.
    samples = np.vstack([np.asarray(frame(i))[::3, ::3] for i in range(0, COUNT, COUNT // 6)])
    palette = common_palette(samples)
    colors = np.array(palette, dtype=np.int16).reshape(-1, 3)
    tree = cKDTree(colors)
    lookup = np.full(1 << 24, -1, dtype=np.int16)
    previous = None
    with io.BytesIO() as out:
        for i in range(COUNT):
            rgb = np.asarray(frame(i))
            if i:
                rgb = rgb[:bottom]
            keys = rgb @ np.array([65536, 256, 1], dtype=np.int32)
            missing = lookup[keys] < 0
            if missing.any():
                lookup[keys[missing]] = tree.query(rgb[missing])[1]
            indices = lookup[keys].astype(np.uint8)
            # Hold tiny colour variations until the visible change accumulates.
            # GIF index 255 leaves the previous frame in place.
            if previous is None:
                previous = indices[:bottom].copy()
                indices[outside] = 255
                first, first_rgb = indices, rgb
                continue
            else:
                changed = (indices != previous) & ~outside[:bottom]
                changed[changed] = np.abs(rgb[changed] - colors[previous[changed]]).max(axis=1) > 3
                previous[changed] = indices[changed]
                indices[~changed] = 255
            indexed = Image.fromarray(indices)
            indexed.putpalette(palette + [0, 0, 0])
            out.writelines(GifImagePlugin.getdata(indexed, duration=DELAY, transparency=255, disposal=1))
        save_loop(path, palette, first, first_rgb, previous, out.getvalue())


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        banners = {theme: banner(page, theme) for theme in ribbon.RIBBONS}
        browser.close()

    def build(theme):
        path = ASSETS / f"hero-{theme}.gif"
        encode(path, *banners[theme])
        print(f"{path}: {COUNT} frames, {path.stat().st_size:,} bytes", flush=True)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(build, banners))


if __name__ == "__main__":
    main()
