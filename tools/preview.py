"""Render a code sample using a generated editor scheme, for README screenshots and visual checks."""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT_DIRS = [Path("/usr/share/fonts/truetype/dejavu"), Path("C:/Windows/Fonts"),
             Path("/Library/Fonts"), Path.home() / "Library/Fonts"]
# Regular, bold, italic file names per family, in order of preference.
FAMILIES = [
    ("DejaVuSansMono.ttf", "DejaVuSansMono-Bold.ttf", "DejaVuSansMono-Oblique.ttf"),
    ("consola.ttf", "consolab.ttf", "consolai.ttf"),
    ("JetBrainsMono-Regular.ttf", "JetBrainsMono-Bold.ttf", "JetBrainsMono-Italic.ttf"),
]


def find_fonts(dirs=None) -> dict | None:
    for d in dirs or FONT_DIRS:
        for reg, bold, ital in FAMILIES:
            if all((Path(d) / f).exists() for f in (reg, bold, ital)):
                return {None: Path(d) / reg, "1": Path(d) / bold, "2": Path(d) / ital}
    return None

# Token name -> scheme attribute that colors it. Reading the XML (not palette.json) means the
# image shows what the IDE will actually draw.
ATTR = {
    "keyword": "DEFAULT_KEYWORD", "function": "DEFAULT_FUNCTION_DECLARATION",
    "type": "DEFAULT_CLASS_NAME", "string": "DEFAULT_STRING",
    "constant": "DEFAULT_CONSTANT", "comment": "DEFAULT_LINE_COMMENT", "error": "ERRORS_ATTRIBUTES",
}

K, F, T, S, C, M, E = "keyword", "function", "type", "string", "constant", "comment", "error"
SAMPLE = [
    [("// Fetch retries a dial until it succeeds or runs out of tries.", M)],
    [("package", K), (" relay", None)],
    [],
    [("const", K), (" ", None), ("maxTries", C), (" = ", None), ("5", C)],
    [],
    [("type", K), (" ", None), ("Link", T), (" ", None), ("struct", K), (" {", None)],
    [("    host ", None), ("string", T)],
    [("    port ", None), ("int", T)],
    [("}", None)],
    [],
    [("func", K), (" (l *", None), ("Link", T), (") ", None), ("Fetch", F), ("() ", None),
     ("error", T), (" {", None)],
    [("    ", None), ("for", K), (" i := ", None), ("0", C), ("; i < ", None), ("maxTries", C),
     ("; i++ {", None)],
    [("        ", None), ("if", K), (" ", None), ("dial", F), ("(l.host, l.port) == ", None),
     ("nil", K), (" {", None)],
    [("            ", None), ("return", K), (" ", None), ("nil", K)],
    [("        }", None)],
    [("    }", None)],
    [("    ", None), ("return", K), (" fmt.", None), ("Errorf", F), ("(", None),
     ('"no route to %s"', S), (", l.", None), ("hots", E), (")", None)],
    [("}", None)],
]


def _colors(path: Path) -> dict:
    return {o.get("name"): o.get("value") for o in ET.parse(path).getroot().find("colors")}


def _scheme(path: Path):
    root = ET.parse(path).getroot()
    attrs = {}
    for opt in root.find("attributes"):
        val = opt.find("value")
        attrs[opt.get("name")] = {o.get("name"): o.get("value") for o in val} if val is not None else {}
    return root.get("name"), attrs


def _rgb(h: str):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


CARET_LINE = 12  # the `if dial(...)` line: shows current-line, caret and active line number together


def render_preview(scheme_path: Path, out: Path, size: int = 18) -> tuple[Path, dict]:
    name, attrs = _scheme(scheme_path)
    cols = _colors(scheme_path)
    text = attrs["TEXT"]
    bg, fg = _rgb(text["BACKGROUND"]), _rgb(text["FOREGROUND"])
    found = find_fonts()
    if found is None:
        raise RuntimeError("no monospace font with regular/bold/italic found; see FAMILIES in tools/preview.py")
    found["3"] = found["1"]  # bold-italic falls back to bold
    fonts = {k: ImageFont.truetype(str(f), size) for k, f in found.items()}
    cw, lh, pad = fonts[None].getlength("M"), int(size * 1.6), 28
    gutter = int(cw * 4)
    width = int(pad * 2 + gutter + cw * max(sum(len(s) for s, _ in line) for line in SAMPLE if line))
    img = Image.new("RGB", (width, pad * 2 + lh * len(SAMPLE)), bg)
    d = ImageDraw.Draw(img)
    boxes = {}
    # Current line, gutter and caret are where the color variants differ most, so draw them.
    cy = pad + CARET_LINE * lh - (lh - size) // 2
    d.rectangle((0, cy, width, cy + lh - 1), fill=_rgb(cols["CARET_ROW_COLOR"]))
    boxes["caret_row"] = (0, cy, width, cy + lh - 1)
    for row in range(len(SAMPLE)):
        num, y = f"{row + 1:>2}", pad + row * lh
        active = row == CARET_LINE
        color = _rgb(cols["LINE_NUMBER_ON_CARET_ROW_COLOR" if active else "LINE_NUMBERS_COLOR"])
        d.text((pad, y), num, fill=color, font=fonts[None])
        if active:
            boxes["active_line_number"] = (pad, y, int(pad + cw * 2), y + size)
    for row, line in enumerate(SAMPLE):
        x, y = pad + gutter, pad + row * lh
        for seg, tok in line:
            a = attrs.get(ATTR.get(tok, ""), {})
            color = _rgb(a["FOREGROUND"]) if "FOREGROUND" in a else fg
            d.text((x, y), seg, fill=color, font=fonts[a.get("FONT_TYPE")])
            x2 = x + cw * len(seg)
            if tok == E:
                # Approximate the IDE's wave underline so error styling is visible in the preview.
                ec, wy = _rgb(a["EFFECT_COLOR"]), y + size + 3
                pts = [(x + i, wy + (2 if (i // 3) % 2 else 0)) for i in range(int(x2 - x))]
                d.line(pts, fill=ec, width=1)
            if tok and tok not in boxes and seg.strip():
                boxes[tok] = (int(x), y, int(x2), y + size)
            x = x2
        if row == CARET_LINE:
            d.rectangle((int(x) + 1, y - 2, int(x) + 3, y + size + 2), fill=_rgb(cols["CARET_COLOR"]))
            boxes["caret"] = (int(x), y - 2, int(x) + 4, y + size + 2)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out, boxes


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from palette import load_palette
    res = ROOT / "src/main/resources/themes"
    for tag, v in load_palette()["variants"].items():
        print(render_preview(res / f"{v['file']}.xml", ROOT / f"docs/preview-{tag}.png")[0])
    sys.exit(0)
