# System488 logos

Use **02 Blueprint** by default. Choose the wordmark when the name needs to
stand alone, or the 488 mark when the name is already visible. Switch to
**03 Solid** when the dimension lines become hard to read, such as in a tab icon
or a compact header.

## Primary downloads

| 02 Blueprint | Transparent SVG | White-background PNG |
| --- | --- | --- |
| Full System488 wordmark | [system488.svg](system488.svg) | [system488.png](system488.png) · 2796 × 578 |
| Standalone 488 logo | [logo.svg](logo.svg) | [logo.png](logo.png) · 1447 × 669 |

## Square, for avatars

“System” sits above the numerals on a square canvas, with the padding included.
Use **Blueprint** for GitHub. Solid is the alternate for very small sizes, where
the outlines get faint. Both have the hole spacing on the right and the hole
diameter above the first 8.

| Square | Transparent SVG | White-background PNG |
| --- | --- | --- |
| Blueprint · for GitHub | [square-blueprint.svg](square-blueprint.svg) | [square-blueprint.png](square-blueprint.png) · 1024 × 1024 |
| Solid · alternate | [square-solid.svg](square-solid.svg) | [square-solid.png](square-solid.png) · 1024 × 1024 |

## Design comparison

| Design | Mark | Wordmark |
| --- | --- | --- |
| 02 Blueprint · primary | [<img src="../../public/brand/system488-blueprint-mark.svg" width="120" alt="Blueprint 488 mark">](../../public/brand/system488-blueprint-mark.svg) | [<img src="../../public/brand/system488-blueprint-wordmark.svg" width="480" alt="Blueprint System488 wordmark">](../../public/brand/system488-blueprint-wordmark.svg) |
| 03 Solid · alternate | [<img src="../../public/brand/system488-solid-mark.svg" width="120" alt="Solid 488 mark">](../../public/brand/system488-solid-mark.svg) | [<img src="../../public/brand/system488-solid-wordmark.svg" width="480" alt="Solid System488 wordmark">](../../public/brand/system488-solid-wordmark.svg) |

## Drawing

The whole name is set in [Inter](https://rsms.me/inter/) ExtraBold (800). Each 8
is drawn as a two-hole beam: its counters are pin holes, **4.8 mm** across with
centers **8 mm apart**. Blueprint outlines the numerals, draws each hole as one
circle with a cross in it, and dimensions the holes as `8` and `Ø4.8`, with
millimeters implied. Solid fills the numerals and cuts the holes out, with the
same cross.

The numerals and dimensions are blue `#074BE8`; “System” is navy `#091E3E`. All
lettering is outlined. The SVGs have transparent backgrounds and are designed for
white.

## Rebuilding

[scripts/brand/logo.py](../../scripts/brand/logo.py) generates the six SVGs in
[public/brand](../../public/brand/) from Inter's variable font. It reuses the
outlined “System” in [system-letters.svg](../../scripts/brand/system-letters.svg).
`logo.svg` and `system488.svg` here are copies of the Blueprint mark and wordmark,
`square-*.svg` are copies of the square versions, `system488-github-avatar.png` is the
Blueprint square, and the favicon is the Solid mark on a square canvas, without
the crosses.

```bash
pip install fonttools brotli skia-pathops
python scripts/brand/logo.py path/to/InterVariable.woff2 public/brand 488
```

The [concepts](concepts/) and [monogram](monogram/) folders keep earlier
explorations and are not rebuilt.

## Website use

The six SVGs in [public/brand](../../public/brand/) are the source files.
Astro serves them under `/brand/`. Use the complete wordmark to preserve spacing
and scale it proportionally.

```html
<img src="/brand/system488-blueprint-wordmark.svg" width="480" height="99" alt="System488">
```

Use `alt=""` when adjacent text already supplies the same name.
