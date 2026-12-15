import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(palette, out):
    return subprocess.run([sys.executable, str(ROOT / "tools/build.py"), "--palette", str(palette), "--out", str(out)],
                          capture_output=True, text=True)


def test_build_writes_four_files(tmp_path):
    r = run(ROOT / "palette.json", tmp_path)
    assert r.returncode == 0, r.stderr
    names = sorted(p.name for p in tmp_path.iterdir())
    for t in ["NetstackDark", "NetstackHighContrast", "NetstackRed", "NetstackYellow", "NetstackBlue"]:
        assert f"{t}.theme.json" in names and f"{t}.xml" in names
    assert len(names) == 10


def test_build_fails_without_writing(tmp_path):
    p = json.loads((ROOT / "palette.json").read_text())
    p["variants"]["dark"]["tokens"]["string"]["color"] = "#1A1A1A"
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(p))
    out = tmp_path / "out"
    out.mkdir()
    r = run(bad, out)
    assert r.returncode == 1
    assert "string" in r.stderr
    assert list(out.iterdir()) == []


def test_build_missing_key_writes_nothing(tmp_path):
    p = json.loads((ROOT / "palette.json").read_text())
    del p["variants"]["hc"]["ui"]["diff_modified"]
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(p))
    out = tmp_path / "out"
    out.mkdir()
    r = run(bad, out)
    assert r.returncode == 1
    assert "variants.hc.ui.diff_modified" in r.stderr and "Traceback" not in r.stderr
    assert list(out.iterdir()) == []
