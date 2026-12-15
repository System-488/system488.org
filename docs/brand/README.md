# System85 logos

Use **02 Blueprint** by default. Choose the wordmark when the name needs to
stand alone, or the 85 mark when the name is already visible. Switch to
**03 Solid** when the dimension lines become hard to read, such as in a tab icon
or a compact header.

## Primary downloads

| 02 Blueprint | Transparent SVG | White-background PNG |
| --- | --- | --- |
| Full System85 wordmark | [system85.svg](system85.svg) | [system85.png](system85.png) · 2448 × 578 |
| Standalone 85 logo | [logo.svg](logo.svg) | [logo.png](logo.png) · 988 × 670 |

## Design comparison

| Design | Mark | Wordmark |
| --- | --- | --- |
| 02 Blueprint · primary | [<img src="../../public/brand/system85-blueprint-mark.svg" width="120" alt="Blueprint 85 mark">](../../public/brand/system85-blueprint-mark.svg) | [<img src="../../public/brand/system85-blueprint-wordmark.svg" width="480" alt="Blueprint System85 wordmark">](../../public/brand/system85-blueprint-wordmark.svg) |
| 03 Solid · alternate | [<img src="../../public/brand/system85-solid-mark.svg" width="120" alt="Solid 85 mark">](../../public/brand/system85-solid-mark.svg) | [<img src="../../public/brand/system85-solid-wordmark.svg" width="480" alt="Solid System85 wordmark">](../../public/brand/system85-solid-wordmark.svg) |

## Drawing

The whole name is set in [Inter](https://rsms.me/inter/) ExtraBold (800). The 8
is drawn as a two-hole beam: each of its counters is replaced by a pin hole, a
counterbore lip around a **4.8 mm** hole, with the centers **8 mm apart**.
Blueprint outlines the numerals and dimensions the holes as `8` and `Ø4.8`, with
millimeters implied. Solid fills the numerals and keeps the holes.

The numerals and dimensions are blue `#074BE8`; “System” is navy `#091E3E`. All
lettering is outlined. The SVGs have transparent backgrounds and are designed for
white.

## Rebuilding

[scripts/brand/logo.py](../../scripts/brand/logo.py) generates the four SVGs in
[public/brand](../../public/brand/) from Inter's variable font. It reuses the
outlined “System” in [system-letters.svg](../../scripts/brand/system-letters.svg).
`logo.svg` and `system85.svg` here are copies of the Blueprint mark and wordmark,
and the favicon is the Solid mark on a square canvas.

```bash
pip install fonttools brotli skia-pathops
python scripts/brand/logo.py path/to/InterVariable.woff2 public/brand 85
```

The [concepts](concepts/) and [monogram](monogram/) folders keep earlier
explorations and are not rebuilt.

## Website use

The four SVGs in [public/brand](../../public/brand/) are the source files.
Astro serves them under `/brand/`. Use the complete wordmark to preserve spacing
and scale it proportionally.

```html
<img src="/brand/system85-blueprint-wordmark.svg" width="480" height="113" alt="System85">
```

Use `alt=""` when adjacent text already supplies the same name.
