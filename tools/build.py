"""Check the palette, then generate every theme file. Nothing is written if the check fails."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gen_scheme import write_schemes  # noqa: E402
from gen_ui import write_ui  # noqa: E402
from palette import ROOT, PaletteError, check_palette, load_palette  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--palette", type=Path, default=ROOT / "palette.json")
    ap.add_argument("--out", type=Path, default=ROOT / "src/main/resources/themes")
    args = ap.parse_args(argv)
    p = load_palette(args.palette)
    try:
        check_palette(p)
    except PaletteError as e:
        print(e, file=sys.stderr)
        return 1
    for path in write_ui(p, args.out) + write_schemes(p, args.out):
        print(path.relative_to(args.out.parent) if args.out.is_relative_to(ROOT) else path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
