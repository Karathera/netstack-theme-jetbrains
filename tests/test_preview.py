import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from gen_scheme import scheme_xml  # noqa: E402
from palette import load_palette  # noqa: E402
from preview import render_preview  # noqa: E402


def colors_in(img, box):
    return {img.getpixel((x, y)) for x in range(box[0], box[2]) for y in range(box[1], box[3])}


def test_preview_reads_scheme(tmp_path):
    xml = scheme_xml("dark", load_palette(ROOT / "palette.json"))
    altered = xml.replace('"DEFAULT_KEYWORD">\n      <value>\n        <option name="FOREGROUND" value="F50354"',
                          '"DEFAULT_KEYWORD">\n      <value>\n        <option name="FOREGROUND" value="00FF00"')
    assert altered != xml
    scheme = tmp_path / "s.xml"
    scheme.write_text(altered)
    png, boxes = render_preview(scheme, tmp_path / "p.png")
    img = Image.open(png).convert("RGB")
    assert (0, 255, 0) in colors_in(img, boxes["keyword"])
    assert (0xF5, 0x03, 0x54) not in colors_in(img, boxes["keyword"])
