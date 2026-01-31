# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

Cookie cutter generator: SVG → OpenSCAD → STL pipeline for 3D printing custom cookie cutters.

## Directory Structure

Organized by shape name:
```
input/{shape-name}/
  ├── {shape-name}.svg              # Source SVG
  ├── {shape-name}-dark.svg          # Processed (light backgrounds removed)
  └── {shape-name}-preview.png       # SVG preview with checkered background

output/{shape-name}/
  ├── {shape-name}.stl               # Final 3D model
  └── {shape-name}-preview.png       # Rendered STL preview

openscad/
  └── cortador.scad                  # Parameterized template (3 layers)

scripts/
  ├── svg-process-dark.py            # Remove light background fills
  ├── svg-to-png-checkered.py        # SVG → PNG with transparency grid
  └── stl-to-png-preview.py          # STL → PNG isometric render

docs/
  └── 02-2026-01-31-svg-import-learnings.md  # Critical SVG constraints
```

## Critical Constraint: OpenSCAD SVG Import

**OpenSCAD ONLY imports filled SVG paths. Stroked paths (`fill="none"`) are completely ignored.**

Before using any SVG:
1. Verify paths have `fill` attributes (not just `stroke`)
2. If stroked: Convert in Inkscape with Path → Stroke to Path
3. Always visually validate STL output with `stl-to-png-preview.py`

See `docs/02-2026-01-31-svg-import-learnings.md` for detailed analysis of this constraint.

## Complete Workflow

### 1. Process SVG (Remove Light Backgrounds)
```sh
./scripts/svg-process-dark.py \
  input/shape-name/shape-name.svg \
  input/shape-name/shape-name-dark.svg
```

Removes light fills (default pattern: `#F[0-9A-Fa-f]{5}`) that OpenSCAD imports as solid rectangles.

### 2. Preview SVG
```sh
./scripts/svg-to-png-checkered.py \
  input/shape-name/shape-name-dark.svg \
  input/shape-name/shape-name-preview.png
```

Creates PNG with checkered background to visualize transparency.

### 3. Export STL with OpenSCAD
```sh
cd openscad
openscad -o ../output/shape-name/shape-name.stl \
  -D svg_file='"../input/shape-name/shape-name-dark.svg"' \
  -D target_width_mm=50 \
  -D source_width_mm=1280 \
  cortador.scad
```

**Parameters:**
- `svg_file`: Relative path to SVG (quote nested: `'"path"'`)
- `target_width_mm`: Desired cookie cutter width (e.g., 50 for 5cm)
- `source_width_mm`: SVG's pixel/unit width when imported by OpenSCAD
  - For SVG with `width="128"`: use 128
  - For SVG with `viewBox="0 0 1280 1451"`: use 1280
  - OpenSCAD imports 1 SVG unit = 1mm
- `part`: Export layer selection (default: "all")
  - `"all"`: Complete 3-layer cookie cutter
  - `"base"`: Bottom layer only (1mm, 2.2mm offset)
  - `"corpo"`: Middle layer only (6mm, 1.2mm offset)
  - `"corte"`: Top cutting layer only (3mm, 0.6mm offset)

### 4. Render STL Preview (CRITICAL VALIDATION)
```sh
./scripts/stl-to-png-preview.py \
  output/shape-name/shape-name.stl \
  output/shape-name/shape-name-preview.png
```

**This step is mandatory** to verify the SVG imported correctly (not just stroked outlines).

## Cookie Cutter Architecture

### 3-Layer Structure (Total: 10mm)

| Layer  | Height | Offset | Z Position | Purpose              |
|--------|--------|--------|------------|----------------------|
| Base   | 1mm    | 2.2mm  | 0mm        | Wide base, stability |
| Corpo  | 6mm    | 1.2mm  | 1mm        | Main body            |
| Corte  | 3mm    | 0.6mm  | 7mm        | Sharp cutting edge   |

Offsets create stepped layers: base is widest, corpo is narrower, corte is sharpest.

### OpenSCAD Template (`openscad/cortador.scad`)

Parameterized template with:
- **svg_file**: Input SVG path
- **Scaling**: Automatic XY scaling (Z unchanged)
- **Part selection**: Export individual layers or complete assembly
- **3-layer design**: Updated from original 2-layer design

Module structure:
- `contorno()`: Imports and scales SVG
- `segmento(z, altura, largura)`: Creates layer at height z with offset
- `base()`, `corpo()`, `corte()`: Individual layer modules

## Python Scripts

All scripts use `uv` with inline PEP 723 dependencies (no global pip installs).

Run with:
```sh
./scripts/script-name.py [args]
```

Dependencies are auto-installed by `uv` on first run.

### svg-process-dark.py
- **Purpose:** Remove light background fills that block cookie cutter shape
- **Tech:** lxml for robust XML/SVG parsing
- **Pattern:** Regex matching (default: `^#F[0-9A-Fa-f]{5}$`)

### svg-to-png-checkered.py
- **Purpose:** Preview SVG with transparency visualization
- **Tech:** rsvg-convert (system) + PIL for compositing
- **Note:** Requires `rsvg-convert` installed (Homebrew: `librsvg`)

### stl-to-png-preview.py
- **Purpose:** Render STL from isometric view for validation
- **Tech:** OpenSCAD rendering with camera positioning
- **Defaults:** 800×600, 35° angle, 45° rotation (isometric-like)

## Processing Times

Complex shapes with offset operations are slow:
- Simple shapes: < 1 second
- Princesa (28K facets): ~2 minutes
- Claudia (35K facets): ~2.5 minutes

This is normal OpenSCAD behavior with `offset()` operations on complex paths.

## Common Issues

### Issue: STL has wrong shape / missing features
**Cause:** SVG uses stroked paths instead of fills
**Solution:** Convert strokes to paths in Inkscape, or use filled SVG

### Issue: STL shows only a rectangle / 12 facets
**Cause:** Light background (`#F6F6F6`) imported as solid shape, blocking design
**Solution:** Run `svg-process-dark.py` to remove light fills

### Issue: "source_width_mm must be set" error
**Cause:** OpenSCAD parameter not provided
**Solution:** Always specify `-D source_width_mm=<value>` matching SVG dimensions

## Adding New Shapes

1. Create directories:
   ```sh
   mkdir -p input/new-shape output/new-shape
   ```

2. Add source SVG:
   ```sh
   cp design.svg input/new-shape/new-shape.svg
   ```

3. Run complete workflow (steps 1-4 above)

4. Verify STL preview shows correct shape before printing

## Tools Required

- **OpenSCAD:** 3D modeling and STL export
- **rsvg-convert:** SVG rendering (from librsvg package)
- **Python 3.10+:** For processing scripts
- **uv:** Python package runner (auto-installs dependencies)
