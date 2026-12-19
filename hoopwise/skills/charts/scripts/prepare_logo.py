"""Turn a local logo and optional palette reference into a proposed settings patch."""
import argparse
import base64
import io
import json
import math
import re
from pathlib import Path

import cairosvg
from defusedxml import ElementTree
from PIL import Image, ImageOps


def svg_pixels(raw):
    # Accept only self-contained geometry. No stylesheets, links, fonts or embedded files.
    if len(raw) > 1024 * 1024:
        raise ValueError("SVG exceeds 1 MiB")
    root = ElementTree.fromstring(raw, forbid_dtd=True)
    shapes = {"svg", "g", "path", "circle", "ellipse", "rect", "line", "polygon", "polyline", "title", "desc"}
    attrs = set(("xmlns viewBox width height x y x1 y1 x2 y2 cx cy r rx ry d points fill stroke "
                 "fill-rule stroke-width stroke-linecap stroke-linejoin stroke-miterlimit transform opacity "
                 "fill-opacity stroke-opacity id role aria-label preserveAspectRatio").split())
    for node in root.iter():
        if node.tag.split("}")[-1] not in shapes or not attrs.issuperset(node.attrib):
            raise ValueError("Export a flat SVG with outlines or use a PNG")
        for key in ("fill", "stroke"):
            color = node.get(key)
            if color and not re.fullmatch(r"#[a-fA-F0-9]{3,8}|[a-zA-Z]+|rgba?\([0-9., %]+\)", color):
                raise ValueError("Only solid SVG fills and strokes are supported")
    # Serialize the parsed tree so processing instructions cannot load external resources.
    if "viewBox" in root.attrib:
        _, _, width, height = map(float, root.get("viewBox").replace(",", " ").split())
    else:
        width, height = (float(root.get(key, "0").removesuffix("px")) for key in ("width", "height"))
    if not all(math.isfinite(side) and side > 0 for side in (width, height)):
        raise ValueError("Supply SVG dimensions or a viewBox")
    scale = 512 / max(width, height)
    clean = ElementTree.tostring(root)
    return cairosvg.svg2png(bytestring=clean, output_width=max(1, round(width * scale)),
                            output_height=max(1, round(height * scale)))


def load_image(raw, svg=False):
    if svg:
        raw = svg_pixels(raw)
    with Image.open(io.BytesIO(raw), formats=["PNG", "JPEG"]) as image:
        if image.width * image.height > 16_000_000:
            raise ValueError("Use an image below 16 megapixels")
        result = ImageOps.exif_transpose(image).convert("RGBA")
        result.info.clear()
        return result


def read_image(path):
    if path.stat().st_size > 8 * 1024 * 1024:
        raise ValueError("Image exceeds 8 MiB")
    return load_image(path.read_bytes(), path.suffix.lower() == ".svg")


def palette(image):
    small = image.copy()
    small.thumbnail((160, 160))
    pixels = [(r, g, b) for r, g, b, a in small.get_flattened_data() if a > 128 and min(r, g, b) < 238]
    if not pixels:
        return {}
    swatches = Image.new("RGB", (len(pixels), 1))
    swatches.putdata(pixels)
    colors = swatches.quantize(6).convert("RGB").getcolors()
    chosen = []
    for _, rgb in sorted(colors, reverse=True):
        if all(sum(abs(a - b) for a, b in zip(rgb, other)) > 96 for other in chosen):
            chosen.append(rgb)
    return {key: "#%02x%02x%02x" % rgb for key, rgb in zip(("primaryColor", "secondaryColor"), chosen)}


def prepare(logo, sample=None):
    if not logo.getbbox():
        raise ValueError("The logo is transparent")
    patch = palette(sample if sample is not None else logo)
    for size in (384, 256, 192, 128, 96, 64):
        logo.thumbnail((size, size), Image.Resampling.LANCZOS)
        output = io.BytesIO()
        logo.save(output, "PNG", optimize=True)
        if output.tell() <= 12 * 1024:
            patch["logoPngBase64"] = base64.b64encode(output.getvalue()).decode("ascii")
            return patch
    raise ValueError("Use a smaller logo")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logo", type=Path)
    parser.add_argument("--sample", type=Path)
    args = parser.parse_args()
    print(json.dumps(prepare(read_image(args.logo), read_image(args.sample) if args.sample else None)))
