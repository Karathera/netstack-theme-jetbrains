"""Generate the IDE UI theme (.theme.json) for each palette variant."""
import json
from pathlib import Path


def ui_theme(variant: str, p: dict) -> dict:
    v = p["variants"][variant]
    u = v["ui"]
    t = v["tokens"]
    # Named colors keep the ui block readable and let one palette change ripple everywhere.
    colors = {
        "bg": v["bg"], "fg": v["fg"], "accent": v["accent"],
        "panel": u["panel"], "panelAlt": u["panel_alt"], "border": u["border"],
        "fgMuted": u["fg_muted"], "selection": u["selection"],
        "selectionInactive": u["selection_inactive"],
        "error": t["keyword"]["color"], "warning": t["constant"]["color"],
        "info": t["function"]["color"], "success": t["string"]["color"],
        "link": t["function"]["color"],
    }
    ui = {
        "*": {
            "background": "panel", "foreground": "fg",
            "infoForeground": "fgMuted", "disabledForeground": "fgMuted",
            "selectionBackground": "selection", "selectionForeground": "fg",
            "selectionInactiveBackground": "selectionInactive",
            "borderColor": "border", "separatorColor": "border",
            "inactiveBackground": "panel", "hoverBackground": "panelAlt",
        },
        "Component": {"focusColor": "accent", "focusedBorderColor": "accent",
                      "borderColor": "border", "errorFocusColor": "error",
                      "warningFocusColor": "warning"},
        "Editor": {"background": "bg", "foreground": "fg"},
        "EditorPane": {"background": "bg"},
        # Classic UI and new UI read different keys; set both so neither falls back to stock colors.
        "MainToolbar": {"background": "panel", "Icon.hoverBackground": "panelAlt"},
        "MainWindow": {"Tab.selectedBackground": "panelAlt"},
        "ToolWindow": {
            "background": "panel",
            "Header": {"background": "panel", "inactiveBackground": "panel"},
            "HeaderTab": {"selectedInactiveBackground": "panelAlt",
                          "hoverBackground": "panelAlt", "underlineColor": "accent"},
            "Button": {"selectedBackground": "selection"},
        },
        "StatusBar": {"background": "panel", "borderColor": "border"},
        "EditorTabs": {
            "background": "panel", "underlinedTabBackground": "bg",
            "underlineColor": "accent", "underlineHeight": 3,
            "selectedForeground": "fg", "inactiveMaskColor": "#00000033",
        },
        "DefaultTabs": {"underlineColor": "accent", "underlinedTabBackground": "panelAlt"},
        "TabbedPane": {"underlineColor": "accent", "focusColor": "panelAlt"},
        "Tree": {"background": "panel", "rowHeight": 22},
        "List": {"background": "panel"},
        "Table": {"background": "panel", "gridColor": "border"},
        "Popup": {"background": "panelAlt", "borderColor": "border",
                  "Header.activeBackground": "panel"},
        "Button": {
            "startBackground": "panelAlt", "endBackground": "panelAlt",
            "startBorderColor": "border", "endBorderColor": "border",
            "default": {"startBackground": "panelAlt", "endBackground": "panelAlt",
                        "startBorderColor": "accent", "endBorderColor": "accent",
                        "foreground": "accent", "focusColor": "accent"},
        },
        "ComboBox": {"background": "panelAlt", "nonEditableBackground": "panelAlt"},
        "TextField": {"background": "bg"},
        "TextArea": {"background": "bg"},
        "ScrollBar": {"thumbColor": "border", "hoverThumbColor": "fgMuted",
                      "Mac.thumbColor": "border", "Mac.hoverThumbColor": "fgMuted"},
        "ProgressBar": {"progressColor": "accent", "indeterminateStartColor": "accent",
                        "indeterminateEndColor": "info", "passedColor": "success",
                        "failedColor": "error"},
        "Notification": {"background": "panelAlt", "borderColor": "border",
                         "errorBackground": "panelAlt", "errorForeground": "error"},
        "Link": {"activeForeground": "link", "hoverForeground": "accent"},
        "Separator": {"separatorColor": "border"},
        "SearchMatch": {"startBackground": "accent", "endBackground": "accent"},
    }
    return {
        "name": v["name"],
        "dark": True,
        "author": "Netstack contributors",
        "editorScheme": f"/themes/{v['file']}.xml",
        "colors": colors,
        "ui": ui,
    }


def write_ui(p: dict, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, v in p["variants"].items():
        path = out_dir / f"{v['file']}.theme.json"
        path.write_text(json.dumps(ui_theme(name, p), indent=2) + "\n")
        paths.append(path)
    return sorted(paths)
