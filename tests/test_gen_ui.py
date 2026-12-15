import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from gen_ui import ui_theme, write_ui  # noqa: E402
from palette import load_palette  # noqa: E402

P = load_palette(ROOT / "palette.json")
COLOR = re.compile(r"#[0-9A-F]{6}([0-9A-F]{2})?")


def flat(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = f"{prefix}.{k}" if prefix and k != "*" else (k if not prefix else f"{prefix}.*")
        if isinstance(v, dict):
            out.update(flat(v, key))
        else:
            out[key] = v
    return out


def resolve(theme, value):
    return theme["colors"].get(value, value)


@pytest.mark.parametrize("variant", ["dark", "hc"])
def test_theme_header(variant):
    t = ui_theme(variant, P)
    v = P["variants"][variant]
    assert t["name"] == v["name"]
    assert t["dark"] is True
    assert t["editorScheme"] == f"/themes/{v['file']}.xml"


@pytest.mark.parametrize("variant", ["dark", "hc"])
def test_theme_wildcard_and_both_uis(variant):
    t = ui_theme(variant, P)
    ui = flat(t["ui"])
    assert resolve(t, ui["*.background"]) == P["variants"][variant]["ui"]["panel"]
    assert "MainToolbar.background" in ui
    assert "ToolWindow.Header.background" in ui


@pytest.mark.parametrize("variant", ["dark", "hc"])
def test_accent_on_active_tab_and_focus(variant):
    t = ui_theme(variant, P)
    ui = flat(t["ui"])
    accent = P["variants"][variant]["accent"]
    assert resolve(t, ui["EditorTabs.underlineColor"]) == accent
    assert resolve(t, ui["Component.focusColor"]) == accent


@pytest.mark.parametrize("variant", ["dark", "hc"])
def test_every_color_well_formed(variant):
    t = ui_theme(variant, P)
    for k, v in t["colors"].items():
        assert COLOR.fullmatch(v), (k, v)
    for k, v in flat(t["ui"]).items():
        if isinstance(v, str) and not k.endswith(("Height", "Size", "Width", "border")):
            assert COLOR.fullmatch(resolve(t, v)), (k, v)


def test_write_ui(tmp_path):
    paths = write_ui(P, tmp_path)
    assert {"NetstackDark.theme.json", "NetstackHighContrast.theme.json", "NetstackRed.theme.json"} <= {p.name for p in paths} and len(paths) == 5
    json.loads(paths[0].read_text())
