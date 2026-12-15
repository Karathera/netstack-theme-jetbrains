import copy
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from palette import PaletteError, check_palette, contrast, load_palette, norm_hex  # noqa: E402


def test_norm_hex():
    assert norm_hex("#ff4f6e") == "#FF4F6E"
    assert norm_hex("FF4F6E") == "#FF4F6E"
    with pytest.raises(ValueError):
        norm_hex("#FFF")


def test_contrast_known():
    assert round(contrast("#FFFFFF", "#000000"), 1) == 21.0


def test_shipped_palette_passes():
    check_palette(load_palette(ROOT / "palette.json"))


def test_shipped_palette_matches_spec():
    p = load_palette(ROOT / "palette.json")
    t = p["variants"]["dark"]["tokens"]
    assert t["keyword"] == {"color": "#F50354", "style": "bold"}
    assert t["comment"] == {"color": "#7D78A2", "style": "italic"}
    assert t["string"]["color"] == "#65FF9F"
    assert p["variants"]["hc"]["tokens"]["function"]["color"] == "#8A8FFF"


def test_low_contrast_fails():
    p = copy.deepcopy(load_palette(ROOT / "palette.json"))
    p["variants"]["hc"]["tokens"]["function"]["color"] = "#333366"
    with pytest.raises(PaletteError) as e:
        check_palette(p)
    assert "function" in str(e.value) and "hc" in str(e.value)


def test_cvd_clash_fails():
    p = copy.deepcopy(load_palette(ROOT / "palette.json"))
    toks = p["variants"]["dark"]["tokens"]
    toks["type"]["color"] = toks["function"]["color"]
    with pytest.raises(PaletteError) as e:
        check_palette(p)
    assert "type" in str(e.value) and "function" in str(e.value)


def test_caret_row_meets_contrast_floor():
    p = copy.deepcopy(load_palette(ROOT / "palette.json"))
    p["variants"]["hc"]["ui"]["caret_row"] = "#2A2440"
    with pytest.raises(PaletteError) as e:
        check_palette(p)
    assert "caret_row" in str(e.value)


def test_missing_ui_key_names_its_path(tmp_path):
    import json
    raw = json.loads((ROOT / "palette.json").read_text())
    del raw["variants"]["hc"]["ui"]["diff_modified"]
    f = tmp_path / "p.json"
    f.write_text(json.dumps(raw))
    with pytest.raises(PaletteError) as e:
        load_palette(f)
    assert "variants.hc.ui.diff_modified" in str(e.value)


def test_bad_hex_names_its_path(tmp_path):
    import json
    raw = json.loads((ROOT / "palette.json").read_text())
    raw["variants"]["dark"]["tokens"]["type"]["color"] = "#6F9"
    f = tmp_path / "p.json"
    f.write_text(json.dumps(raw))
    with pytest.raises(PaletteError) as e:
        load_palette(f)
    assert "variants.dark.tokens.type" in str(e.value)
