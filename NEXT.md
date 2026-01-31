# Next Session Context

Delete this file after reading.

## Key Finding: DPI Conversion

OpenSCAD interprets unitless SVG pixel values at **72 DPI**, not 1:1.

**Formula:** `source_width_mm = pixels / 72 * 25.4`

| SVG width | source_width_mm |
|-----------|-----------------|
| 128px     | 45mm            |
| 256px     | 90mm            |
| 1280px    | 451mm           |

The smiley STL was 21.8mm instead of expected 50mm because we used `source_width_mm=128` instead of `45`.

## Immediate Next Steps

1. **Regenerate smiley with correct scaling:**
   ```sh
   cd openscad
   openscad -o ../output/smiley/smiley.stl \
     -D 'svg_file="../input/smiley/smiley-processed.svg"' \
     -D target_width_mm=50 \
     -D source_width_mm=45 \
     cortador.scad
   ```

2. **Verify size is now ~54mm** (50mm target + offsets)

3. **Update cortador.scad header comments** with DPI conversion info

4. **Consider adding auto-detection** of SVG dimensions to svg-process.py

## Files to Review

- `docs/openscad/svg-import.md` - New reference doc with DPI info
- `scripts/stl-to-png-preview.py` - Updated with auto-fit camera
- `scripts/svg-process.py` - New unified script (replaces svg-process-dark.py)

## Scaling Test Results

Wall thickness scales with the shape (not constant). At larger scales, walls appear thinner relative to overall size. This may or may not be desirable for cookie cutters.
