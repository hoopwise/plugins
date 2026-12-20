"""Rebuild the OpenAI marketplace upload from an explicit list of public files."""

from io import BytesIO
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

PACKAGE = Path(__file__).resolve().parent / "hoopwise"
CODEX = PACKAGE.parents[1] / "codex" / "hoopwise"

# Preserve the original entry order and Info-ZIP metadata for byte comparison.
ENTRIES = (
    ".codex-plugin/", ".codex-plugin/plugin.json", ".mcp.json",
    "skills/", "skills/charts/", "skills/charts/SKILL.md",
    "skills/analysis/", "skills/analysis/SKILL.md",
    "skills/branding/", "skills/branding/SKILL.md",
    "assets/", "assets/hoopwise.png", "README.md", "LICENSE",
)


def entry(name):
    timestamp, mtime = {
        ".codex-plugin/": ((9, 51, 20), "9853266b"),
        ".codex-plugin/plugin.json": ((9, 51, 20), "9853266b"),
        ".mcp.json": ((9, 51, 22), "9953266b"),
    }.get(name, ((9, 50, 44), "7453266b"))
    info = ZipInfo(name, (2026, 12, 19, *timestamp))
    info.create_system = 3
    info.create_version = 30
    # Original extended timestamp and Unix UID/GID fields.
    info.extra = bytes.fromhex("5554050003" + mtime + "75780b000104e803000004e8030000")
    if info.is_dir():
        info.extract_version = 10
        info.external_attr = 0x41ED0010
    else:
        info.compress_type = ZIP_DEFLATED
        info.internal_attr = int(not name.endswith(".png"))
        info.external_attr = (0o100600 if name.endswith(".json") else 0o100644) << 16
    return info


def build():
    version = json.loads((PACKAGE / ".codex-plugin/plugin.json").read_bytes())["version"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Expected a numeric major.minor.patch version")
    output = Path(f"hoopwise-openai-{version}.zip")
    payload = BytesIO()
    with ZipFile(payload, "w") as archive:
        for name in ENTRIES:
            source = CODEX if name.startswith("skills/") or name == "LICENSE" else PACKAGE
            archive.writestr(entry(name), b"" if name.endswith("/") else (source / name).read_bytes())
    with output.open("xb") as target:
        target.write(payload.getbuffer())
    print(output)


if __name__ == "__main__":
    build()
