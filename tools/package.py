"""Zip the plugin JAR without Gradle, for quick installs from disk."""
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build import main as build  # noqa: E402
from palette import ROOT  # noqa: E402

RES = ROOT / "src/main/resources"


def version() -> str:
    return re.search(r"^pluginVersion=(.+)$", (ROOT / "gradle.properties").read_text(), re.M).group(1).strip()


def package(out: Path | None = None) -> Path:
    # Regenerate first so the JAR can never ship themes that are stale against palette.json.
    if build([]) != 0:
        raise SystemExit("palette check failed; not packaging")
    out = out or ROOT / f"dist/netstack-{version()}.jar"
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("META-INF/MANIFEST.MF", "Manifest-Version: 1.0\r\n\r\n")
        for f in sorted(RES.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(RES).as_posix())
    return out


if __name__ == "__main__":
    print(package())
