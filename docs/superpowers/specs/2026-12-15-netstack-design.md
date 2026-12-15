# Netstack — design (short)

Date: 2026-12-15 · Status: awaiting approval

## Intent
Original neon-noir color themes for JetBrains IDEs, inspired by the general
cyberpunk-genre look, published free on JetBrains Marketplace. The owner uses
them daily and lists them publicly. Claude does all of the writing and building.

## Goals
- Two themes in one plugin: **Netstack Dark** and **Netstack High Contrast**.
- Cover the whole IDE (UI theme) plus the editor color scheme, console, and diff/VCS colors.
- Colorblind-safe: token types differ by brightness and font style, not by hue alone.
- Reproducible: every theme file is generated from one palette file.

## Non-goals
- Light variant (may come later).
- Custom icons or fonts.

## Anti-goals (failure even if it works)
- Using CD Projekt trademarks ("Cyberpunk", "Cyberpunk 2077") in the name, logo or
  marketing, or any of the game's art, logos, fonts or screenshots.
- Unreadable neon: any syntax token under 4.5:1 contrast against the editor background
  (checked on the caret line too).

## Constraints
- Marketplace approval: original name; no "Plugin"/"IntelliJ"/JetBrains product names;
  40×40 px (0.4×0.4 in) SVG logo; working vendor website and email.
- First upload is manual by the owner (JetBrains account, developer agreement).
- Claude's workspace can't reach JetBrains/Maven servers, so Gradle builds run on the
  owner's machine or in GitHub Actions.

## Approaches
1. Python build script only — no SDK, builds anywhere; no sandbox IDE or `publishPlugin`.
2. Gradle IntelliJ Platform template only — `runIde`/`verifyPlugin`/`publishPlugin`; heavy, can't run here.
3. **Both (chosen by owner):** Python generates the theme files from the palette, and Gradle
   packages, verifies and publishes them. Python can also zip a JAR directly as a fallback.

## Design
- `palette.json`: the single source of truth (named colors + roles for each variant).
- `tools/build.py`: writes `src/main/resources/themes/*.theme.json` and `*.xml` (editor schemes),
  and checks contrast and colorblind separation; the build fails if the thresholds are missed.
- `tools/package.py`: zips a JAR without Gradle (fallback / quick local install).
- Gradle (IntelliJ Platform Gradle Plugin 2.x, Kotlin DSL): `runIde`, `verifyPlugin`,
  `buildPlugin`, `publishPlugin` (token from a CI secret the owner sets).
- GitHub Actions: build + verify on push; publish on tag (after the first manual upload).
- Plugin: name "Netstack", ID `com.<owner>.netstack`, MIT license, 40×40 SVG logo (original mark).

## Palette (approved via preview, editable)
Dark bg `#0D0B16`, text `#E6E3EF`; HC bg `#000000`, text `#FFFFFF`.

| Token    | Dark      | HC        | Style  |
|----------|-----------|-----------|--------|
| keyword           | `#F50354` (red)          | `#FF6675` | bold   |
| function          | `#6B6DFF` (violet-blue)  | `#8A8FFF` | —      |
| type              | `#0AAE85` (teal)         | `#05B888` | —      |
| string            | `#65FF9F` (bright green) | `#55FF98` | —      |
| constant / number | `#FF8A2B` (orange)       | `#FF912D` | —      |
| comment           | `#7D78A2` (grey)         | `#A6A1C8` | italic |
| accent            | `#F1E43A`                | `#FFF04D` | caret, selection, active tab |

Contrast (on both the editor background and the caret line): every Dark syntax color ≥4.5:1; every HC color ≥7:1.
Separation check (Machado 2009 CVD simulation, CIELAB ΔE): the worst pair of syntax tokens
across normal, deutan, protan and tritan vision is ≥18 (accent vs text under tritan: 16.8).

## Left to the builder
Exact UI key coverage, diff/VCS colors, logo artwork, README screenshots.

## Decisions log
| # | Decision | Rejected | Why |
|---|----------|----------|-----|
| 1 | Original name and palette; no CDPR marks or assets | "Cyberpunk 2077" naming | CDPR trademarks; Marketplace bans third-party trademarked names |
| 2 | Name "Netstack" | — | Owner's pick; Marketplace search showed 0 results; the only USPTO filing is dead; nearest uses (Keysight NetStack, Go netstack lib) are other markets |
| 3 | Dark + High Contrast | Dark only; Dark + Light | HC helps colorblind/laptop readability; neon washes out on light backgrounds |
| 4 | Build: Python + Gradle | Python only; Gradle only | Owner wants sandbox/verify/publish tooling; Python keeps generation reproducible |
| 5 | Bright cyan dropped | `#2FE3E8` cyan | Cyan merged with body text under protanopia (ΔE 2.1) |
| 7 | Token hues: green strings, orange constants, teal types, violet-blue functions | Draft 1 (orchid strings, amber numbers, blue types, teal functions) | Owner's pick; shades tuned by script for contrast and CVD separation |
| 8 | Keyword red deepened to crimson | `#FF4F6E` | Keeps it apart from orange constants under deuteranopia |
| 9 | HC syntax colors ≥7:1 | 4.5:1 floor | A high-contrast theme should meet the stricter contrast level |
| 6 | Token separation by style + brightness | Hue only | Owner's colorblind-friendly requirement |
| 10 | IntelliJ Platform Gradle Plugin 2.20.1, target IDE `intellijIdea("2026.3")` | `intellijIdeaCommunity` | Versions shown in JetBrains' Gradle plugin docs (retrieved 2026-12-15); recheck for a newer 2.x before first CI run |
| 11 | Gradle wrapper 9.0.0 | Local Gradle 8.14 | Gradle plugin 2.x requires Gradle ≥9.0.0 |
| 12 | Placeholder plugin ID `com.netstack.theme`, vendor email/URL TODO | — | Owner supplies real vendor details before upload |
| 13 | Every `DEFAULT_*` language key mapped to a palette role | Set only the main ~17 keys | Final review: unset keys inherit Darcula colors (e.g. purple fields, orange semicolons) in Java/Kotlin/Python/C |
| 14 | Contrast also checked on the caret line; Dark comment → `#7D78A2`, HC keyword → `#FF6675`, HC type → `#05B888`, caret rows darker | Check editor background only | Final review: HC keyword fell to 6.2:1 on the line being edited |
| 15 | Identifier-under-caret = accent underline, no background tint | Tinted background | A tint drops token contrast below the floor |
| 16 | Gradle Python interpreter configurable (`-Ppython=`; default `py` on Windows) | Hard-coded `python3` | Owner's desktop runs Windows |
| 17 | Build renders all four files in memory, then writes atomically; palette errors name the key path | Write as generated | Final review: a missing key left a half-updated theme set |
