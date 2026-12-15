import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from gen_scheme import WAVE_UNDERSCORE, scheme_xml, write_schemes  # noqa: E402
from palette import load_palette  # noqa: E402

P = load_palette(ROOT / "palette.json")
VARIANTS = ["dark", "hc"]


def hx(c):
    return c.lstrip("#")


def attrs(root):
    out = {}
    for opt in root.find("attributes"):
        val = opt.find("value")
        out[opt.get("name")] = {o.get("name"): o.get("value") for o in val} if val is not None else {}
    return out


def colors(root):
    return {o.get("name"): o.get("value") for o in root.find("colors")}


@pytest.mark.parametrize("variant", VARIANTS)
def test_root_and_text(variant):
    v = P["variants"][variant]
    root = ET.fromstring(scheme_xml(variant, P))
    assert root.tag == "scheme"
    assert root.get("name") == v["name"]
    assert root.get("parent_scheme") == "Darcula"
    text = attrs(root)["TEXT"]
    assert text["FOREGROUND"] == hx(v["fg"]) and text["BACKGROUND"] == hx(v["bg"])


TOKEN_KEYS = {
    "keyword": ["DEFAULT_KEYWORD"],
    "function": ["DEFAULT_FUNCTION_DECLARATION", "DEFAULT_FUNCTION_CALL"],
    "type": ["DEFAULT_CLASS_NAME", "DEFAULT_INTERFACE_NAME"],
    "string": ["DEFAULT_STRING"],
    "constant": ["DEFAULT_NUMBER", "DEFAULT_CONSTANT"],
    "comment": ["DEFAULT_LINE_COMMENT", "DEFAULT_BLOCK_COMMENT", "DEFAULT_DOC_COMMENT"],
}
FONT = {"bold": "1", "italic": "2", None: None}


@pytest.mark.parametrize("variant", VARIANTS)
def test_token_attributes(variant):
    v = P["variants"][variant]
    a = attrs(ET.fromstring(scheme_xml(variant, P)))
    for token, keys in TOKEN_KEYS.items():
        t = v["tokens"][token]
        for key in keys:
            assert a[key]["FOREGROUND"] == hx(t["color"]), key
            assert a[key].get("FONT_TYPE") == FONT[t["style"]], key


@pytest.mark.parametrize("variant", VARIANTS)
def test_errors_wave_underline(variant):
    v = P["variants"][variant]
    err = attrs(ET.fromstring(scheme_xml(variant, P)))["ERRORS_ATTRIBUTES"]
    assert err["EFFECT_COLOR"] == hx(v["tokens"]["keyword"]["color"])
    assert err["EFFECT_TYPE"] == WAVE_UNDERSCORE == "2"


@pytest.mark.parametrize("variant", VARIANTS)
def test_caret_console_diff(variant):
    v = P["variants"][variant]
    root = ET.fromstring(scheme_xml(variant, P))
    c, a = colors(root), attrs(root)
    assert c["CARET_COLOR"] == hx(v["accent"])
    assert c["SELECTION_BACKGROUND"] == hx(v["ui"]["editor_selection"])
    assert c["CONSOLE_BACKGROUND_KEY"] == hx(v["bg"])
    for k in ("CONSOLE_NORMAL_OUTPUT", "CONSOLE_ERROR_OUTPUT", "CONSOLE_SYSTEM_OUTPUT", "CONSOLE_USER_INPUT"):
        assert "FOREGROUND" in a[k], k
    for k in ("DIFF_INSERTED", "DIFF_DELETED", "DIFF_MODIFIED"):
        assert "BACKGROUND" in a[k], k


@pytest.mark.parametrize("variant", VARIANTS)
def test_only_palette_colors(variant):
    v = P["variants"][variant]
    allowed = {hx(c) for c in [v["bg"], v["fg"], v["accent"], *v["ui"].values(),
                               *(t["color"] for t in v["tokens"].values())]}
    used = set(re.findall(r'value="([0-9A-F]{6})"', scheme_xml(variant, P)))
    assert used and used <= allowed, used - allowed


def test_write_schemes(tmp_path):
    paths = write_schemes(P, tmp_path)
    assert sorted(p.name for p in paths) == ["NetstackDark.xml", "NetstackHighContrast.xml"]
