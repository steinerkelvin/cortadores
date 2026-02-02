# 2026-01-31: DPI Correction and Documentation Fix

## Problem Discovered

The `cortador.scad` file contained incorrect documentation stating "OpenSCAD imports 1 SVG unit = 1mm", which led to incorrect `source_width_mm` values being used in all example commands.

**Reality:** OpenSCAD interprets unitless SVG pixel values at **72 DPI** (PostScript standard).

**Formula:** `source_width_mm = pixels / 72 * 25.4`

**Impact:** Cookie cutters were being generated at approximately 2.8x smaller than intended when following the documentation.

### Example: Smiley Face

- SVG dimensions: 128 × 128 px (unitless)
- **Incorrect** source_width_mm: 128 (from old docs)
- **Correct** source_width_mm: 45 (128 / 72 * 25.4)
- Result with target_width_mm=50:
  - Old: ~21.8mm (wrong)
  - New: ~54mm (correct, includes offsets)

## Changes Made

### 1. Fixed cortador.scad Documentation

**File:** `openscad/cortador.scad`

**Lines 27-34:** Updated scaling instructions with correct DPI formula
- Removed incorrect "1 SVG unit = 1mm" statement
- Added 72 DPI conversion formula
- Included calculation examples

**Lines 41-68:** Fixed all example commands
- smiley.svg: `source_width_mm=128` → `45` (with formula comment)
- princesa.svg: `source_width_mm=1280` → `451` (with formula comment)
- All 4 example commands corrected

### 2. Enhanced svg-process.py

**File:** `scripts/svg-process.py`

Added automatic dimension detection and reporting:
- New function: `extract_svg_dimensions()`
- Extracts width/height from SVG attributes or viewBox
- Detects unitless vs explicit units (mm, in, etc.)
- Calculates recommended `source_width_mm` using 72 DPI for unitless values
- Reports dimensions after processing

**Example output:**
```
SVG Dimensions:
  Size: 128 × 128 px (unitless)
  Recommended source_width_mm: 45
  (calculated via 72 DPI: 128 / 72 * 25.4)
```

### 3. Regenerated All Smiley STLs

All smiley cookie cutters regenerated with correct `source_width_mm=45`:

| File | Target Width | Previous (wrong) | Now (correct) |
|------|--------------|------------------|---------------|
| smiley.stl | 50mm | ~21.8mm | ~54mm |
| smiley-2x.stl | 100mm | ~43.6mm | ~108mm |
| smiley-4x.stl | 200mm | ~87.2mm | ~216mm |
| smiley-check.stl | 50mm | ~21.8mm | ~54mm |

All previews regenerated to verify correct geometry.

### 4. Created Tall Variant

**File:** `output/smiley/smiley-tall.stl`

Experimented with increased corpo height:
- Base: 1mm (standard)
- Corpo: **12mm** (vs 6mm standard, 2x taller)
- Corte: 3mm (standard)
- Total: **16mm** (vs 10mm standard)

Creates a deeper cookie cutter for thicker dough.

## Verification

- ✅ Dimension detection working correctly
- ✅ STL previews show proper geometry
- ✅ Documentation now consistent across all files
- ✅ Formula matches reference docs (`docs/openscad/svg-import.md`)

## Related Files

Reference documentation (already correct, unchanged):
- `docs/openscad/svg-import.md` - Contains accurate DPI conversion info
- `CLAUDE.md` - Contains correct DPI formula and examples

## Command Reference

### Generate with correct scaling:
```sh
# For 128px wide SVG:
openscad -o output.stl \
  -D 'svg_file="input.svg"' \
  -D target_width_mm=50 \
  -D source_width_mm=45 \
  cortador.scad

# For 1280px wide SVG:
openscad -o output.stl \
  -D 'svg_file="input.svg"' \
  -D target_width_mm=50 \
  -D source_width_mm=451 \
  cortador.scad
```

### Custom corpo height:
```sh
openscad -o tall.stl \
  -D 'svg_file="input.svg"' \
  -D target_width_mm=50 \
  -D source_width_mm=45 \
  -D altura_corpo=12 \
  cortador.scad
```

## Notes

- The 72 DPI standard comes from PostScript/PDF conventions
- Only applies to **unitless** pixel values
- SVGs with explicit units (width="50mm") should use those values directly
- `scripts/svg-to-png-checkered.py` already had correct DPI handling logic
