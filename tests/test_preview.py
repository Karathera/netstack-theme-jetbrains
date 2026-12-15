import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from gen_scheme import scheme_xml  # noqa: E402
from palette import load_palette  # noqa: E402
from preview import render_preview  # noqa: E402


def colors_in(img, box):
    return {img.getpixel((x, y)) for x in range(box[0], box[2]) for y in range(box[1], box[3])}


@pytest.mark.skipif(__import__("preview").find_fonts() is None, reason="no supported monospace font installed")
def test_preview_reads_scheme(tmp_path):
    pal = load_palette(ROOT / "palette.json")
    kw = pal["variants"]["dark"]["tokens"]["keyword"]["color"].lstrip("#")
    xml = scheme_xml("dark", pal)
    altered = xml.replace(f'"DEFAULT_KEYWORD">\n      <value>\n        <option name="FOREGROUND" value="{kw}"',
                          '"DEFAULT_KEYWORD">\n      <value>\n        <option name="FOREGROUND" value="00FF00"')
    assert altered != xml
    scheme = tmp_path / "s.xml"
    scheme.write_text(altered)
    png, boxes = render_preview(scheme, tmp_path / "p.png")
    img = Image.open(png).convert("RGB")
    assert (0, 255, 0) in colors_in(img, boxes["keyword"])
    assert tuple(int(kw[i:i + 2], 16) for i in (0, 2, 4)) not in colors_in(img, boxes["keyword"])


def test_font_lookup_returns_none_when_no_fonts(tmp_path):
    from preview import find_fonts
    assert find_fonts([tmp_path]) is None
