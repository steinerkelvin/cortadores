# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

Cookie cutter generator: SVG → OpenSCAD → STL pipeline for 3D printing custom cookie cutters.

## Directory Structure

```
projects/{shape-name}/
  ├── {shape-name}.svg              # Source SVG
  ├── {shape-name}-processed.svg    # Processed (strokes→fills, light backgrounds removed)
  ├── {shape-name}.stl              # Final 3D model
  └── {shape-name}-preview.png      # Rendered STL preview

openscad/
  └── cortador.scad                 # Parameterized template (3 layers)

scripts/
  ├── svg-process.py                # Convert strokes→fills + remove light backgrounds
  ├── svg-to-png-checkered.py       # SVG → PNG with transparency grid (optional)
  └── stl-to-png-preview.py         # STL → PNG isometric render

docs/
  ├── openscad/                     # Reference documentation
  │   └── svg-import.md             # SVG import constraints and DPI conversion
  └── logs/                         # Session logs
```

## Critical Constraint: OpenSCAD SVG Import

**OpenSCAD ONLY imports filled SVG paths. Stroked paths (`fill="none"`) are completely ignored.**

The `svg-process.py` script handles this automatically by:

1. Converting stroked paths to filled paths (via Inkscape CLI)
2. Removing light background fills that would block the design

See `docs/openscad/svg-import.md` for detailed reference.

## Complete Workflow

### 1. Process SVG (Convert Strokes + Remove Light Backgrounds)

```sh
./scripts/svg-process.py \
  projects/shape-name/shape-name.svg \
  projects/shape-name/shape-name-processed.svg
```

This script:

- Detects and converts stroked paths to filled paths (using Inkscape)
- Removes light fills (default pattern: `#F[0-9A-Fa-f]{5}`)

Options:

- `--skip-stroke-convert`: Only remove light fills (skip Inkscape conversion)
- `--skip-fill-removal`: Only convert strokes (keep light fills)
- `--pattern "regex"`: Custom pattern for light fill detection

### 2. Preview SVG (Optional)

```sh
./scripts/svg-to-png-checkered.py \
  projects/shape-name/shape-name-processed.svg \
  projects/shape-name/shape-name-processed.png
```

Creates PNG with checkered background to visualize transparency. This step is optional.

### 3. Export STL with OpenSCAD

```sh
cd openscad
openscad -o ../projects/shape-name/shape-name.stl \
  -D svg_file='"../projects/shape-name/shape-name-processed.svg"' \
  -D target_width_mm=50 \
  -D source_width_mm=45 \
  cortador.scad
```

**Parameters:**

- `svg_file`: Relative path to SVG (quote nested: `'"path"'`)
- `target_width_mm`: Desired cookie cutter width (e.g., 50 for 5cm)
- `source_width_mm`: SVG's actual width in mm as interpreted by OpenSCAD
  - **Important:** OpenSCAD uses 72 DPI for unitless pixel values
  - Formula: `source_width_mm = pixels / 72 * 25.4`
  - Example: `width="128"` → `source_width_mm=45` (not 128!)
  - If SVG has explicit units (`width="50mm"`), use that value directly
- `part`: Export layer selection (default: "all")
  - `"all"`: Complete 3-layer cookie cutter
  - `"base"`: Bottom layer only (1mm, 2.2mm offset)
  - `"corpo"`: Middle layer only (6mm, 1.2mm offset)
  - `"corte"`: Top cutting layer only (3mm, 0.6mm offset)

### 4. Render STL Preview (CRITICAL VALIDATION)

```sh
./scripts/stl-to-png-preview.py \
  projects/shape-name/shape-name.stl \
  projects/shape-name/shape-name-preview.png
```

**This step is mandatory** to verify the SVG imported correctly.

## Translation Maintenance

Before creating commits that modify documentation:

1. **Check translation files for consistency:**
   - If `README.md` changed → update `README.pt-BR.md`
   - If `README.pt-BR.md` changed → verify `README.md` alignment

2. **Validation checklist:**
   - [ ] Section headings match between versions
   - [ ] Code examples are identical
   - [ ] File paths and commands are consistent
   - [ ] Version-specific notes are present in both

3. **Use git diff to identify changes:**
   ```sh
   git diff README.md README.pt-BR.md
   ```

**Note:** This is a manual process - no automated hooks configured. Claude should proactively remind about translation updates when documentation changes are committed.

## Cookie Cutter Architecture

### 3-Layer Structure (Total: 10mm)

| Layer | Height | Offset | Z Position | Purpose              |
| ----- | ------ | ------ | ---------- | -------------------- |
| Base  | 1mm    | 2.2mm  | 0mm        | Wide base, stability |
| Corpo | 6mm    | 1.2mm  | 1mm        | Main body            |
| Corte | 3mm    | 0.6mm  | 7mm        | Sharp cutting edge   |

Offsets create stepped layers: base is widest, corpo is narrower, corte is sharpest.

## Python Scripts

All scripts use `uv` with inline PEP 723 dependencies (no global pip installs).

```sh
./scripts/script-name.py [args]
```

Dependencies are auto-installed by `uv` on first run.

## Common Issues

### Issue: STL has wrong shape / missing features

**Cause:** SVG uses stroked paths instead of fills
**Solution:** Run `svg-process.py` (automatically converts strokes to fills)

### Issue: STL is wrong size

**Cause:** Incorrect `source_width_mm` value (didn't account for 72 DPI conversion)
**Solution:** Calculate: `source_width_mm = svg_pixel_width / 72 * 25.4`

### Issue: STL shows only a rectangle / 12 facets

**Cause:** Light background imported as solid shape, blocking design
**Solution:** Run `svg-process.py` (automatically removes light fills)

## Tools Required

- **OpenSCAD:** 3D modeling and STL export
- **Inkscape:** SVG stroke-to-path conversion (CLI)
- **rsvg-convert:** SVG rendering (from librsvg package)
- **Python 3.10+:** For processing scripts
- **uv:** Python package runner (auto-installs dependencies)

Install on macOS:

```sh
brew install openscad inkscape librsvg
```
