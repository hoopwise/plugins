"""Render a comparison or preview from a HoopWise result. No network or saved state."""
import argparse
import base64
import json
import math
import re
import warnings
from pathlib import Path
from xml.etree import ElementTree

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.colors import to_rgb
from PIL import Image

from prepare_logo import load_image

# Both export paths use the installed plugin's attribution, independent of the chart input.
HOOPWISE_MARK = (Path(__file__).resolve().parents[1] / "assets" / "hoopwise-mark.svg").read_bytes().strip()
SOURCE_TEXT = "Data: HoopWise"

CONTROLS = {
    "en": {
        "full": "Season", "recent": "Last 5", "game": "Game", "games": "games",
        "comparison": "Comparison", "of": "of", "hint": "Hover or tap a game",
        "select": "Select a team", "scroll": "Scroll for all {count}", "ranking": "Ranking",
        "average": "Dashed line = selected team average",
        "ascending": "Lowest first", "descending": "Highest first",
    },
    "el": {
        "full": "Σεζόν", "recent": "Τελευταίοι 5", "game": "Αγώνας", "games": "αγώνες",
        "comparison": "Σύγκριση", "of": "από", "hint": "Επιλέξτε έναν αγώνα",
        "select": "Επιλέξτε ομάδα", "scroll": "Κύλιση για όλες τις ομάδες ({count})", "ranking": "Κατάταξη",
        "average": "Διακεκομμένη γραμμή = μέσος όρος ομάδας",
        "ascending": "Αύξουσα σειρά", "descending": "Φθίνουσα σειρά",
    },
}


def chart_controls(style, data):
    """A one-off language overrides the saved preference without changing it."""
    language = data.get("language", style.get("language", "en")).strip().casefold()
    locale = {"greek": "el", "ελληνικά": "el", "english": "en"}.get(language, language)
    if "controls" in data:
        controls = data["controls"]
        if not re.fullmatch(r"[a-z]{2,3}(-[a-z0-9]{2,8})*", locale):
            raise ValueError("Supply the chart language as a language tag with custom controls")
        if (not isinstance(controls, dict) or controls.keys() != CONTROLS["en"].keys()
                or not all(isinstance(s, str) and s.strip() and len(s) <= 120 for s in controls.values())):
            raise ValueError("Provide a complete set of translated controls")
        return locale, controls
    code = locale.split("-")[0]
    if code not in CONTROLS:
        warnings.warn("Using English controls. Supply a language tag and translated controls for this language.")
        return "en", CONTROLS["en"]
    return code, CONTROLS[code]


def luminance(color):
    r, g, b = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in to_rgb(color)]
    return .2126 * r + .7152 * g + .0722 * b


def contrast(background, preferred):
    lighter, darker = sorted([luminance(background), luminance(preferred)], reverse=True)
    return (lighter + .05) / (darker + .05)


def ink_color(background, preferred):
    if contrast(background, preferred) >= 4.5:
        return preferred
    return "#ffffff" if luminance(background) < .18 else "#151515"


def plot_color(style, background):
    """Keep data marks visible even when the brand palette matches the paper."""
    primary = style.get("primaryColor", "#ff5e1a")
    if contrast(background, primary) >= 2.5:
        return primary
    return ink_color(background, style.get("secondaryColor", "#231f20"))


def watermark(background):
    # Keep the orange fill visible on orange paper with a thin HoopWise charcoal outline.
    if math.dist(to_rgb(background), to_rgb("#ff5e1a")) >= .35:
        return HOOPWISE_MARK
    svg = ElementTree.fromstring(HOOPWISE_MARK)
    svg.attrib.update(stroke="#231f20", **{"stroke-width": "12", "stroke-linejoin": "round"})
    return ElementTree.tostring(svg)


def add_marks(fig, ax, attribution):
    """Call after layout, with free space in the header and footer."""
    style = attribution.get("style", {})
    width, height = fig.get_size_inches()

    def place(image, x, y, max_width, max_height, alpha=1, left=False, centered=False):
        scale = min(max_width * width / image.width, max_height * height / image.height)
        w, h = scale * image.width / width, scale * image.height / height
        if centered:
            x, y = x + w / 2, y - h / 2
        slot = fig.add_axes([x if left else x - w, y, w, h])
        slot.imshow(image, alpha=alpha)
        slot.set_axis_off()

    background = style.get("background", "#ffffff")
    partner = attribution.get("partner")
    if partner:
        logo = load_image(base64.b64decode(partner["logoPngBase64"], validate=True))
        if luminance(background) < .18:
            plate = Image.new("RGBA", logo.size, "white")
            plate.alpha_composite(logo)
            logo = plate
        left = style.get("logoPlacement") == "top-left"
        place(logo, .055 if left else .945, .85, .19, .095, left=left)
    plot = ax.get_position()
    mark = load_image(watermark(background), svg=True)
    place(mark, plot.x0 + plot.width / 2, plot.y0 + plot.height / 2,
          plot.width * .38, plot.height * .42, alpha=.19, centered=True)
    ink = ink_color(background, "#231f20")
    fig.text(.055, .045, SOURCE_TEXT, color=ink, family="DejaVu Sans", fontsize=11, parse_math=False)


def interactive(attribution, output, data):
    """Embed display fields only. Never interpolate caller input into executable JS or markup."""
    style = attribution.get("style", {})
    series = data.get("series", {})
    names = [name for name, _ in data["rows"]]
    if len(set(names)) != len(names) or not all(isinstance(name, str) and name for name in names):
        raise ValueError("Provide unique row labels")
    if series:
        if set(series) != set(names):
            raise ValueError("Provide a complete game history for each team or omit series")
        for name, value in data["rows"]:
            games = series[name]
            if not games or any(not isinstance(label, str) or not isinstance(n, int) or not 0 <= n <= 1000
                                for label, n in games):
                raise ValueError("Provide game labels and non-negative integer scores")
            if abs(sum(score for _, score in games) / len(games) - value) > .050001:
                raise ValueError("Season average does not match the game sample")
    partner = attribution.get("partner")
    background = style.get("background", "#ffffff")
    display = {k: style[k] for k in ("font", "logoPlacement", "organizationName") if k in style}
    display.update(background=background, primaryColor=plot_color(style, background),
                   ink=ink_color(background, style.get("secondaryColor", "#231f20")))
    brand = {"mark": "data:image/svg+xml;base64," + base64.b64encode(watermark(background)).decode(),
             "sourceText": SOURCE_TEXT, "sourceInk": ink_color(background, "#231f20")}
    if partner:
        brand.update(name=partner["name"], logo="data:image/png;base64," + partner["logoPngBase64"])
    language, controls = chart_controls(style, data)
    payload = {"brand": brand, "style": display, "controls": controls, "data": {
        key: data[key] for key in ("title", "subtitle", "unit", "highlight", "rows", "series") if key in data}}
    encoded = json.dumps(payload, allow_nan=False, separators=(",", ":")).replace("<", r"\u003c")
    template = Path(__file__).with_name("interactive.html").read_text(encoding="utf-8")
    path = Path(output).with_suffix(".html")
    template = template.replace('lang="en"', f'lang="{language}"', 1)
    path.write_text(template.replace("__HOOPWISE_PAYLOAD__", encoded), encoding="utf-8")
    return path


def render(attribution, output, data=None):
    if data is None:
        data = {"title": "Chart preview", "subtitle": "Illustrative data · Points per game",
                "rows": [["Team A", 89.2], ["Team B", 84.4], ["Team C", 78.1]]}
    if not data["rows"] or any(not isinstance(v, (int, float)) or not math.isfinite(v) for _, v in data["rows"]):
        raise ValueError("Provide finite values and disclose any omitted rows")
    style = attribution.get("style", {})
    fmt = style.get("format", "png")
    if fmt == "html":
        return interactive(attribution, output, data)
    ratio = style.get("aspectRatio", "16:9")
    if fmt not in ("svg", "png", "pdf") or ratio not in ("16:9", "4:3", "1:1", "4:5", "9:16"):
        raise ValueError("Unsupported export settings")
    x, y = map(int, ratio.split(":"))
    width = 12 if x > y else 9
    bg = style.get("background", "#ffffff")
    ink = ink_color(bg, style.get("secondaryColor", "#231f20"))
    primary = plot_color(style, bg)
    font = style.get("font", "Arial")
    if font not in font_manager.get_font_names():
        font = "DejaVu Sans"
    with mpl.rc_context({"font.family": font, "text.parse_math": False, "text.usetex": False}):
        fig = plt.figure(figsize=(width, width * y / x), dpi=144, facecolor=bg)
        rows = sorted(data["rows"], key=lambda row: row[1], reverse=True)
        labels, values = zip(*rows)
        highlight = data.get("highlight", labels[0])
        start = .27 if attribution.get("partner") and style.get("logoPlacement") == "top-left" else .055
        fig.add_artist(Rectangle((start, .94), .04, .009, transform=fig.transFigure, facecolor=primary))
        fig.text(start, .855, data["title"], fontsize=23 if x > y else 18, color=ink, weight="bold")
        fig.text(start, .798, data["subtitle"], fontsize=11, color=ink, alpha=.78)
        label = style.get("organizationName")
        if label and not attribution.get("partner") and not data.get("unit"):
            fig.text(.945, .045, label, fontsize=11, color=ink, ha="right")
        if data.get("unit"):
            fig.text(.945, .045, data["unit"], fontsize=10, color=ink, ha="right")
        ax = fig.add_axes([.37, .135, .465, .595], facecolor=bg)
        ax.set_xlim(0, 1)
        ax.set_ylim(len(rows), 0)
        ax.set_axis_off()
        low, high = min(0, min(values)), max(0, max(values))
        span = high - low or 1
        for index, (name, value) in enumerate(rows):
            cy = index + .5
            active = name == highlight
            weight = "bold" if active else "normal"
            ax.plot([-.68, 1.24], [index, index], color=ink, alpha=.14, linewidth=.7, clip_on=False)
            ax.text(-.675, cy, f"{index+1:02d}", va="center", color=ink, alpha=.6, fontsize=10)
            ax.text(-.57, cy, name, va="center", color=ink, weight=weight, fontsize=12 if x > y else 10)
            ax.text(1.235, cy, str(value), ha="right", va="center", fontsize=16, color=ink, weight="bold")
            for offset, length, color, alpha in [(0, 1, ink, .065),
                    ((min(0, value) - low) / span, abs(value) / span, primary if active else ink, 1 if active else .72)]:
                if length:
                    ax.add_patch(FancyBboxPatch((offset, cy - .105), length, .21, linewidth=0,
                                 boxstyle="round,pad=0,rounding_size=0.005", facecolor=color, alpha=alpha))
        ax.plot([-.68, 1.24], [len(rows)] * 2, color=ink, alpha=.14, linewidth=.7, clip_on=False)
        if low < 0:
            ax.axvline(-low / span, color=ink, alpha=.55, linewidth=1)
        add_marks(fig, ax, attribution)
        path = Path(output).with_suffix("." + fmt)
        fig.savefig(path, format=fmt)
        plt.close(fig)
        return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("settings", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--data", type=Path)
    parser.add_argument("--format", choices=("html", "png", "svg", "pdf"))
    args = parser.parse_args()
    settings = json.loads(args.settings.read_text(encoding="utf-8"))
    data = json.loads(args.data.read_text(encoding="utf-8")) if args.data else None
    if args.format:
        settings["attribution"].setdefault("style", {})["format"] = args.format
    print(render(settings["attribution"], args.output, data))
