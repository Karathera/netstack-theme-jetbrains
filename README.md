# Netstack

Neon-noir dark themes for JetBrains IDEs (IntelliJ IDEA, GoLand, PyCharm, CLion, Rider, and the rest, 2023.3+).

- **Netstack Dark**: red, magenta, cyan and yellow on near-black; matches the Netstack VS Code theme.
- **Netstack High Contrast**: pure black background, every syntax color at least 7:1 contrast.

![Netstack Dark](docs/preview-dark.png)
![Netstack High Contrast](docs/preview-hc.png)

## Colorblind-friendly by design

Every syntax color is checked by `tools/palette.py` before the themes are built:

- contrast against the editor background (WCAG ratio);
- separation between every pair of token colors under simulated deuteranopia, protanopia and tritanopia.

Token types also differ by style, not hue alone: **keywords are bold**, *comments are italic*, errors get a wave underline.

| Token | Color | Style |
|---|---|---|
| Keyword | red | bold |
| Function | magenta | |
| Type | cyan | |
| String | orange | |
| Constant / number | yellow | |
| Comment | green | italic |
| Variable | white | |

## Install

- **Marketplace:** Settings → Plugins → Marketplace → search "Netstack".
- **From disk:** Settings → Plugins → ⚙ → Install Plugin from Disk… → pick the `.jar` or `.zip`.

Then Settings → Appearance & Behavior → Appearance → Theme → Netstack Dark / Netstack High Contrast.

## Change the colors

1. Edit `palette.json`.
2. `python3 tools/build.py` — fails and names the problem if a color breaks a contrast or colorblind check; nothing is written.
3. `python3 tools/package.py` → `dist/netstack-<version>.jar` (no Gradle needed), or `./gradlew buildPlugin`.

## Develop

```
python3 -m pytest -q          # palette, generators, packaging, CI config
./gradlew runIde              # sandbox IDE with the theme installed
./gradlew verifyPlugin        # JetBrains compatibility check
```

Releases: bump `pluginVersion` in `gradle.properties`, add a line to `CHANGELOG.md`, push a `v*` tag. The
`release` workflow publishes with the `PUBLISH_TOKEN` repository secret (a JetBrains Marketplace token).

## License

MIT © Baruek. Source: https://github.com/Karathera/netstack-theme-jetbrains
