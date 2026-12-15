"""Generate the editor color scheme (.xml) for each palette variant."""
import xml.etree.ElementTree as ET
from pathlib import Path

# IntelliJ TextAttributes codes as they appear in exported schemes:
# FONT_TYPE 1 = bold, 2 = italic; EFFECT_TYPE 2 = wave underline (used by stock schemes for errors).
FONT_TYPE = {"bold": "1", "italic": "2", None: None}
WAVE_UNDERSCORE = "2"

# DEFAULT_* keys are what language plugins inherit from, so setting only these themes every language.
TOKEN_KEYS = {
    "keyword": ["DEFAULT_KEYWORD"],
    "function": ["DEFAULT_FUNCTION_DECLARATION", "DEFAULT_FUNCTION_CALL",
                 "DEFAULT_INSTANCE_METHOD", "DEFAULT_STATIC_METHOD"],
    "type": ["DEFAULT_CLASS_NAME", "DEFAULT_INTERFACE_NAME", "DEFAULT_CLASS_REFERENCE"],
    "string": ["DEFAULT_STRING", "DEFAULT_VALID_STRING_ESCAPE"],
    "constant": ["DEFAULT_NUMBER", "DEFAULT_CONSTANT", "DEFAULT_STATIC_FIELD"],
    "comment": ["DEFAULT_LINE_COMMENT", "DEFAULT_BLOCK_COMMENT", "DEFAULT_DOC_COMMENT", "DEFAULT_DOC_MARKUP"],
}

# Every other DefaultLanguageHighlighterColors key. Unset keys fall back to Darcula's own colors,
# which would leak non-palette (and lower-contrast) colors into Java, Kotlin, Python, C and markup.
# Roles: a token name or "fg" (body text, as VS Code uses for punctuation); optional font type and effect.
EXTRA_KEYS = {
    "DEFAULT_IDENTIFIER": ("variable",), "DEFAULT_LOCAL_VARIABLE": ("variable",),
    "DEFAULT_REASSIGNED_LOCAL_VARIABLE": ("variable", None, "1"), "DEFAULT_GLOBAL_VARIABLE": ("variable", "1"),
    "DEFAULT_INSTANCE_FIELD": ("variable",),
    "DEFAULT_PARAMETER": ("fg", "2"), "DEFAULT_REASSIGNED_PARAMETER": ("fg", "2", "1"),
    "DEFAULT_OPERATION_SIGN": ("fg",), "DEFAULT_BRACES": ("fg",), "DEFAULT_PARENTHS": ("fg",),
    "DEFAULT_BRACKETS": ("fg",), "DEFAULT_DOT": ("fg",), "DEFAULT_SEMICOLON": ("fg",),
    "DEFAULT_COMMA": ("fg",), "DEFAULT_LABEL": ("constant", "2"),
    "DEFAULT_DOC_COMMENT_TAG": ("comment", "3"), "DEFAULT_DOC_COMMENT_TAG_VALUE": ("type", "2"),
    "DEFAULT_INVALID_STRING_ESCAPE": ("keyword", None, WAVE_UNDERSCORE),
    "DEFAULT_PREDEFINED_SYMBOL": ("type", "2"), "DEFAULT_HIGHLIGHTED_REFERENCE": ("string", None, "1"),
    "DEFAULT_METADATA": ("function",), "DEFAULT_TAG": ("keyword",), "DEFAULT_ATTRIBUTE": ("constant",),
    "DEFAULT_ENTITY": ("constant",),
}


def _h(c: str) -> str:
    return c.lstrip("#")


def _attr(parent, name, **opts):
    opt = ET.SubElement(parent, "option", name=name)
    val = ET.SubElement(opt, "value")
    for k, v in opts.items():
        if v is not None:
            ET.SubElement(val, "option", name=k, value=v)


def scheme_xml(variant: str, p: dict) -> str:
    v = p["variants"][variant]
    u, t = v["ui"], v["tokens"]
    tc = {k: _h(x["color"]) for k, x in t.items()}
    root = ET.Element("scheme", name=v["name"], version="142", parent_scheme="Darcula")

    cols = ET.SubElement(root, "colors")
    for name, val in [
        ("CARET_COLOR", v["accent"]), ("CARET_ROW_COLOR", u["caret_row"]),
        ("SELECTION_BACKGROUND", u["editor_selection"]), ("SELECTION_FOREGROUND", v["fg"]),
        ("LINE_NUMBERS_COLOR", u["line_number"]), ("LINE_NUMBER_ON_CARET_ROW_COLOR", u["line_number_active"]),
        ("GUTTER_BACKGROUND", v["bg"]), ("INDENT_GUIDE", u["border"]),
        ("SELECTED_INDENT_GUIDE", u["line_number"]), ("RIGHT_MARGIN_COLOR", u["border"]),
        ("WHITESPACES", u["border"]), ("TEARLINE_COLOR", u["border"]),
        ("CONSOLE_BACKGROUND_KEY", v["bg"]),
        ("ADDED_LINES_COLOR", t["string"]["color"]), ("MODIFIED_LINES_COLOR", t["function"]["color"]),
        ("DELETED_LINES_COLOR", t["keyword"]["color"]),
        ("FILESTATUS_ADDED", t["string"]["color"]), ("FILESTATUS_MODIFIED", t["function"]["color"]),
        ("FILESTATUS_DELETED", u["fg_muted"]), ("FILESTATUS_UNKNOWN", t["constant"]["color"]),
        ("FILESTATUS_IDEA_FILESTATUS_IGNORED", u["line_number"]),
    ]:
        ET.SubElement(cols, "option", name=name, value=_h(val))

    attrs = ET.SubElement(root, "attributes")
    _attr(attrs, "TEXT", FOREGROUND=_h(v["fg"]), BACKGROUND=_h(v["bg"]))
    for token, keys in TOKEN_KEYS.items():
        for key in keys:
            _attr(attrs, key, FOREGROUND=tc[token], FONT_TYPE=FONT_TYPE[t[token]["style"]])
    roles = {"fg": _h(v["fg"]), "muted": _h(u["fg_muted"]), "accent": _h(v["accent"]), **tc}
    for key, (role, *rest) in EXTRA_KEYS.items():
        font, effect = (rest + [None, None])[:2]
        # Effects use the text's own color so underlines stay as distinct as the token itself.
        _attr(attrs, key, FOREGROUND=roles[role], FONT_TYPE=font,
              EFFECT_COLOR=roles[role] if effect else None, EFFECT_TYPE=effect)
    _attr(attrs, "ERRORS_ATTRIBUTES", EFFECT_COLOR=tc["keyword"], EFFECT_TYPE=WAVE_UNDERSCORE,
          ERROR_STRIPE_COLOR=tc["keyword"])
    _attr(attrs, "WARNING_ATTRIBUTES", EFFECT_COLOR=tc["constant"], EFFECT_TYPE=WAVE_UNDERSCORE,
          ERROR_STRIPE_COLOR=tc["constant"])
    _attr(attrs, "SEARCH_RESULT_ATTRIBUTES", BACKGROUND=_h(u["editor_selection"]),
          ERROR_STRIPE_COLOR=_h(v["accent"]))
    # Underline rather than tint: a tinted background would pull token contrast below the floor.
    _attr(attrs, "IDENTIFIER_UNDER_CARET_ATTRIBUTES", EFFECT_COLOR=_h(v["accent"]), EFFECT_TYPE="1",
          ERROR_STRIPE_COLOR=_h(v["accent"]))
    _attr(attrs, "TEXT_SEARCH_RESULT_ATTRIBUTES", BACKGROUND=_h(u["editor_selection"]),
          ERROR_STRIPE_COLOR=_h(v["accent"]))
    _attr(attrs, "MATCHED_BRACE_ATTRIBUTES", FOREGROUND=_h(v["accent"]), FONT_TYPE="1")
    _attr(attrs, "CONSOLE_NORMAL_OUTPUT", FOREGROUND=_h(v["fg"]))
    _attr(attrs, "CONSOLE_ERROR_OUTPUT", FOREGROUND=tc["keyword"])
    _attr(attrs, "CONSOLE_SYSTEM_OUTPUT", FOREGROUND=_h(u["fg_muted"]))
    _attr(attrs, "CONSOLE_USER_INPUT", FOREGROUND=tc["string"], FONT_TYPE="2")
    _attr(attrs, "DIFF_INSERTED", BACKGROUND=_h(u["diff_inserted"]), ERROR_STRIPE_COLOR=tc["string"])
    _attr(attrs, "DIFF_DELETED", BACKGROUND=_h(u["diff_deleted"]), ERROR_STRIPE_COLOR=tc["keyword"])
    _attr(attrs, "DIFF_MODIFIED", BACKGROUND=_h(u["diff_modified"]), ERROR_STRIPE_COLOR=tc["function"])

    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode") + "\n"


def write_schemes(p: dict, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, v in p["variants"].items():
        path = out_dir / f"{v['file']}.xml"
        path.write_text(scheme_xml(name, p))
        paths.append(path)
    return sorted(paths)
