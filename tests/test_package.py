import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from package import package  # noqa: E402

THEMES = ["NetstackDark", "NetstackHighContrast", "NetstackRed", "NetstackYellow", "NetstackBlue"]


@pytest.fixture(scope="module")
def jar(tmp_path_factory):
    return package(tmp_path_factory.mktemp("dist") / "netstack.jar")


def test_jar_contents(jar):
    names = set(zipfile.ZipFile(jar).namelist())
    assert {"META-INF/plugin.xml", "META-INF/pluginIcon.svg"} <= names
    for t in THEMES:
        assert f"themes/{t}.theme.json" in names and f"themes/{t}.xml" in names


def test_theme_providers_resolve(jar):
    z = zipfile.ZipFile(jar)
    root = ET.fromstring(z.read("META-INF/plugin.xml"))
    providers = root.findall("./extensions/themeProvider")
    assert len(providers) == 5
    ids = [p.get("id") for p in providers]
    assert len(set(ids)) == len(ids)
    for p in providers:
        assert p.get("path").lstrip("/") in z.namelist()


def test_descriptor_fields(jar):
    root = ET.fromstring(zipfile.ZipFile(jar).read("META-INF/plugin.xml"))
    assert root.findtext("name") == "Netstack"
    assert root.findtext("version") == "0.2.0"
    iv = root.find("idea-version")
    assert iv.get("since-build") == "233" and iv.get("until-build") is None
    assert root.findtext("depends") == "com.intellij.modules.platform"
    assert len(root.findtext("description")) >= 40


def test_logo_is_40px(jar):
    svg = ET.fromstring(zipfile.ZipFile(jar).read("META-INF/pluginIcon.svg"))
    assert svg.get("width") == "40" and svg.get("height") == "40"


def test_no_third_party_marks(jar):
    z = zipfile.ZipFile(jar)
    for n in z.namelist():
        text = z.read(n).decode("utf-8", "ignore")
        assert not re.search(r"cyberpunk|2077|cd ?projekt", text, re.I), n


def test_vendor_and_id(jar):
    z = zipfile.ZipFile(jar)
    root = ET.fromstring(z.read("META-INF/plugin.xml"))
    assert root.findtext("id") == "com.karathera.netstack-theme"
    vendor = root.find("vendor")
    assert vendor.text == "Baruek"
    assert vendor.get("email") == "kara@baruek.net"
    assert vendor.get("url") == "https://github.com/Karathera/netstack-theme-jetbrains"
    assert "TODO" not in z.read("META-INF/plugin.xml").decode()
    ids = [p.get("id") for p in root.findall("./extensions/themeProvider")]
    assert all(i.startswith("com.karathera.netstack-theme.") for i in ids)
