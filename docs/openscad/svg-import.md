# OpenSCAD SVG Import Reference

## Critical Constraints

### 1. Only Filled Paths Are Imported

**OpenSCAD ONLY imports filled SVG paths. Stroked paths (`fill="none"`) are completely ignored.**

```xml
<!-- IGNORED by OpenSCAD -->
<circle cx="64" cy="64" r="60" fill="none" stroke="#000" stroke-width="6"/>

<!-- IMPORTED by OpenSCAD -->
<circle cx="64" cy="64" r="60" fill="#000"/>
```

**Solution:** Use `svg-process.py` to convert strokes to filled paths via Inkscape CLI.

### 2. DPI Conversion (72 DPI)

**OpenSCAD interprets unitless SVG dimensions at 72 DPI.**

| SVG Attribute | OpenSCAD Interpretation |
|---------------|------------------------|
| `width="128"` (pixels) | 128 ÷ 72 × 25.4 = **45.2mm** |
| `width="128mm"` | **128mm** |
| `width="1in"` | **25.4mm** |
| `viewBox="0 0 128 128"` only | Uses viewBox at 72 DPI |

**Formula:** `actual_mm = pixels / 72 * 25.4`

**For `source_width_mm` parameter:**
- SVG with `width="128"` → use `source_width_mm=45` (not 128)
- SVG with `width="128mm"` → use `source_width_mm=128`

## Supported Elements

| Element | Requirement |
|---------|-------------|
| `<path>` | Must have `fill` attribute |
| `<circle>` | Must have `fill` attribute |
| `<rect>` | Must have `fill` attribute |
| `<polygon>` | Must have `fill` attribute |
| `<ellipse>` | Must have `fill` attribute |

## Supported Attributes

- `viewBox` - Coordinate system definition
- `width` / `height` - Size (with DPI conversion for unitless values)
- `fill` - Only presence matters, not color value
- `fill-rule` - Always uses `evenodd` regardless of specified value
- `transform` - Basic transforms (translate, scale, rotate)

## NOT Supported

| Element/Attribute | Behavior |
|-------------------|----------|
| `stroke` only (no fill) | **Completely ignored** |
| `fill="none"` | Element ignored |
| `stroke-width` | Ignored |
| `<text>` | Not imported |
| `<image>` | Not imported |
| Gradients | Treated as solid fill |
| Patterns | Not supported |

## Stroke-to-Path Conversion

Inkscape CLI converts strokes to filled paths:

```sh
inkscape --actions="select-all:all;object-stroke-to-path" \
  --export-filename="output.svg" input.svg
```

A stroked circle becomes a filled ring (donut shape) with actual geometry.

## Workflow Integration

1. **Process SVG:** `./scripts/svg-process.py input.svg output-processed.svg`
2. **Calculate source_width_mm:** Check SVG width, apply DPI formula if unitless
3. **Export STL:** Use calculated `source_width_mm` in OpenSCAD
4. **Validate:** Always render preview to verify correct import

## References

- [OpenSCAD User Manual - SVG Import](https://en.wikibooks.org/wiki/OpenSCAD_User_Manual/Importing_Geometry/SVG_Import)
- [Inkscape CLI Reference](https://wiki.inkscape.org/wiki/Using_the_Command_Line)
