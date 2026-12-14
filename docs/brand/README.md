# System85 logos

Use **02 Blueprint** by default. Choose the wordmark when the name needs to
stand alone, or the 85 mark when the name is already visible. Switch to
**03 Solid** when the dimension lines become hard to read, such as in a tab icon
or a compact header.

## Primary downloads

| 02 Blueprint | Transparent SVG | White-background PNG |
| --- | --- | --- |
| Full System85 wordmark | [system85.svg](system85.svg) | [system85.png](system85.png) · 2448 × 612 |
| Standalone 85 logo | [logo.svg](logo.svg) | [logo.png](logo.png) · 988 × 888 |

## Design comparison

| Design | Mark | Wordmark |
| --- | --- | --- |
| 02 Blueprint · primary | [<img src="../../public/brand/system85-blueprint-mark.svg" width="120" alt="Blueprint 85 mark">](../../public/brand/system85-blueprint-mark.svg) | [<img src="../../public/brand/system85-blueprint-wordmark.svg" width="480" alt="Blueprint System85 wordmark">](../../public/brand/system85-blueprint-wordmark.svg) |
| 03 Solid · alternate | [<img src="../../public/brand/system85-solid-mark.svg" width="120" alt="Solid 85 mark">](../../public/brand/system85-solid-mark.svg) | [<img src="../../public/brand/system85-solid-wordmark.svg" width="480" alt="Solid System85 wordmark">](../../public/brand/system85-solid-wordmark.svg) |

## Drawing

The 8 is a two-hole beam. The centers are **8 mm apart** and each hole is
**4.8 mm in diameter**. Blueprint shows these as `8` and `Ø4.8`, with millimeters
implied. The 5 in the name is rounded. Keep the precise diameter in the drawing.

The numerals and dimensions are blue `#074BE8`. The wordmark sets “System” in
navy `#091E3E` using [Inter](https://rsms.me/inter/) ExtraBold (800). All lettering
is outlined. The SVGs have transparent backgrounds and are designed for white.

## Website use

The four SVGs in [public/brand](../../public/brand/) are the source files.
Astro serves them under `/brand/`. Use the complete wordmark to preserve spacing
and scale it proportionally.

```html
<img src="/brand/system85-blueprint-wordmark.svg" width="480" height="120" alt="System85">
```

Use `alt=""` when adjacent text already supplies the same name.
