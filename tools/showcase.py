"""Compose every theme's preview into one labeled side-by-side PNG for the READMEs."""
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gen_scheme import scheme_xml  # noqa: E402
from palette import ROOT, load_palette  # noqa: E402
from preview import find_fonts, render_preview  # noqa: E402

ORDER = ["dark", "red", "yellow", "blue", "hc"]


def make_showcase(out: Path = ROOT / "netstack-themes.png") -> tuple[Path, list]:
    p = load_palette()
    label_font = ImageFont.truetype(str(find_fonts()["1"]), 22)
    panels = []
    with tempfile.TemporaryDirectory() as tmp:
        for name in ORDER:
            v = p["variants"][name]
            xml = Path(tmp) / f"{name}.xml"
            xml.write_text(scheme_xml(name, p))
            png, _ = render_preview(xml, Path(tmp) / f"{name}.png")
            panels.append((v["name"], Image.open(png).convert("RGB"), v))
    gap, head = 12, 52
    w = sum(img.width for _, img, _ in panels) + gap * (len(panels) - 1)
    h = head + max(img.height for _, img, _ in panels)
    sheet = Image.new("RGB", (w, h), (8, 8, 8))
    d = ImageDraw.Draw(sheet)
    x = 0
    for title, img, v in panels:
        accent = tuple(int(v["accent"][i:i + 2], 16) for i in (1, 3, 5))
        # A text label plus an accent bar: the name identifies the theme without relying on its color.
        d.rectangle((x, head - 6, x + img.width, head - 1), fill=accent)
        d.text((x + 12, 12), title, fill=(235, 235, 235), font=label_font)
        sheet.paste(img, (x, head))
        x += img.width + gap
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    return out, [(t, img.size) for t, img, _ in panels]


if __name__ == "__main__":
    print(make_showcase()[0])
