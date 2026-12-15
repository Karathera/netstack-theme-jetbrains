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
    assert {"NetstackDark.xml", "NetstackHighContrast.xml", "NetstackBlue.xml"} <= {p.name for p in paths} and len(paths) == 5


# Final review fix: every DefaultLanguageHighlighterColors key must be set, or Darcula's colors leak in.
ALL_DEFAULT_KEYS = """DEFAULT_IDENTIFIER DEFAULT_NUMBER DEFAULT_KEYWORD DEFAULT_STRING DEFAULT_BLOCK_COMMENT
DEFAULT_LINE_COMMENT DEFAULT_DOC_COMMENT DEFAULT_OPERATION_SIGN DEFAULT_BRACES DEFAULT_DOT DEFAULT_SEMICOLON
DEFAULT_COMMA DEFAULT_PARENTHS DEFAULT_BRACKETS DEFAULT_LABEL DEFAULT_CONSTANT DEFAULT_LOCAL_VARIABLE
DEFAULT_REASSIGNED_LOCAL_VARIABLE DEFAULT_GLOBAL_VARIABLE DEFAULT_FUNCTION_DECLARATION DEFAULT_FUNCTION_CALL
DEFAULT_PARAMETER DEFAULT_REASSIGNED_PARAMETER DEFAULT_CLASS_NAME DEFAULT_INTERFACE_NAME DEFAULT_CLASS_REFERENCE
DEFAULT_INSTANCE_METHOD DEFAULT_INSTANCE_FIELD DEFAULT_STATIC_METHOD DEFAULT_STATIC_FIELD DEFAULT_DOC_MARKUP
DEFAULT_DOC_COMMENT_TAG DEFAULT_DOC_COMMENT_TAG_VALUE DEFAULT_VALID_STRING_ESCAPE DEFAULT_INVALID_STRING_ESCAPE
DEFAULT_PREDEFINED_SYMBOL DEFAULT_HIGHLIGHTED_REFERENCE DEFAULT_METADATA DEFAULT_TAG DEFAULT_ATTRIBUTE
DEFAULT_ENTITY""".split()


@pytest.mark.parametrize("variant", VARIANTS)
def test_every_default_key_has_palette_foreground(variant):
    v = P["variants"][variant]
    allowed = {hx(c) for c in [v["fg"], v["accent"], v["ui"]["fg_muted"],
                               *(t["color"] for t in v["tokens"].values())]}
    a = attrs(ET.fromstring(scheme_xml(variant, P)))
    for key in ALL_DEFAULT_KEYS:
        assert a.get(key, {}).get("FOREGROUND") in allowed, key


@pytest.mark.parametrize("variant", VARIANTS)
def test_find_highlight_and_ignored_files_themed(variant):
    root = ET.fromstring(scheme_xml(variant, P))
    assert "BACKGROUND" in attrs(root)["TEXT_SEARCH_RESULT_ATTRIBUTES"]
    assert "FILESTATUS_IDEA_FILESTATUS_IGNORED" in colors(root)


@pytest.mark.parametrize("variant", VARIANTS)
def test_identifier_under_caret_keeps_text_background(variant):
    a = attrs(ET.fromstring(scheme_xml(variant, P)))["IDENTIFIER_UNDER_CARET_ATTRIBUTES"]
    assert "BACKGROUND" not in a  # a tinted background would drop token contrast below the floor


@pytest.mark.parametrize("variant", VARIANTS)
def test_vscode_role_mapping(variant):
    v = P["variants"][variant]
    root = ET.fromstring(scheme_xml(variant, P))
    a, c = attrs(root), colors(root)
    tok = {k: hx(t["color"]) for k, t in v["tokens"].items()}
    assert a["DEFAULT_IDENTIFIER"]["FOREGROUND"] == tok["variable"]
    assert a["DEFAULT_INSTANCE_FIELD"]["FOREGROUND"] == tok["variable"]
    assert a["DEFAULT_METADATA"]["FOREGROUND"] == tok["function"]
    assert a["DEFAULT_SEMICOLON"]["FOREGROUND"] == hx(v["fg"])
    assert c["LINE_NUMBER_ON_CARET_ROW_COLOR"] == hx(v["ui"]["line_number_active"])
    assert c["CARET_COLOR"] == hx(v["accent"])
