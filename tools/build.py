"""Check the palette, then generate every theme file. Nothing is written if the check fails."""
import argparse
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import json  # noqa: E402

from gen_scheme import scheme_xml  # noqa: E402
from gen_ui import ui_theme  # noqa: E402
from palette import ROOT, PaletteError, check_palette, load_palette  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--palette", type=Path, default=ROOT / "palette.json")
    ap.add_argument("--out", type=Path, default=ROOT / "src/main/resources/themes")
    args = ap.parse_args(argv)
    try:
        p = load_palette(args.palette)
        check_palette(p)
        # Render everything in memory first, so a failure can never leave a half-updated theme set.
        files = {}
        for name, v in p["variants"].items():
            files[f"{v['file']}.theme.json"] = json.dumps(ui_theme(name, p), indent=2) + "\n"
            files[f"{v['file']}.xml"] = scheme_xml(name, p)
    except (PaletteError, KeyError) as e:
        print(e if isinstance(e, PaletteError) else f"palette is missing key {e}", file=sys.stderr)
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    for fname, text in files.items():
        fd, tmp = tempfile.mkstemp(dir=args.out, suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            f.write(text)
        os.replace(tmp, args.out / fname)
        print(args.out / fname)
    return 0


if __name__ == "__main__":
    sys.exit(main())
