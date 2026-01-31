# SVG Import Learnings - Cookie Cutter Workflow

**Date:** 2026-01-31
**Context:** Implemented automated SVG processing and OpenSCAD rendering pipeline

## Critical Discovery: OpenSCAD SVG Import Constraint

### The Problem

OpenSCAD's `import()` function **only imports filled SVG shapes**, not stroked paths.

**Example of what doesn't work:**
```xml
<!-- Stroked path - OpenSCAD ignores this -->
<circle cx="64" cy="64" r="60" fill="none" stroke="#000" stroke-width="6"/>
<path d="M40 76c8 18 40 18 48 0" fill="none" stroke="#000" stroke-width="8"/>
```

**Example of what works:**
```xml
<!-- Filled shape - OpenSCAD imports this -->
<circle cx="64" cy="64" r="60" fill="#000"/>
<path d="M40 76..." fill="#000"/>
```

### Why This Matters

Cookie cutters need the **outline contour** of the design. If the SVG uses strokes to define the outline (common in illustration software), OpenSCAD won't see it.

**Result:** Empty or incorrect cookie cutter shapes.

## Test Case Failure: smiley.svg

### What We Expected
- Simple 128×128 SVG with clear smiley face
- Quick test case for the workflow
- Would produce a circular cookie cutter with smiley features

### What Actually Happened
- SVG had correct dimensions but wrong structure
- Used `fill="none"` stroked paths for outline
- Only the filled eye circles imported
- STL showed a disc with two tiny holes (eyes), not a smiley outline

### The Lesson
**Simple ≠ Suitable**. Test data needs to match production constraints, not just dimensional requirements.

## Implementation Learnings

### 1. End-to-End Validation is Essential

**What we did:**
- Tested SVG processor ✓ (removed light fills correctly)
- Tested PNG converter ✓ (created preview with checkered background)
- Tested OpenSCAD export ✓ (STL files generated without errors)

**What we missed:**
- Visual validation of the STL output
- Verification that the imported shape matched the source

**Fix:** Created `stl-to-png-preview.py` to render STL files. This immediately revealed the problem.

### 2. Use Real Data for Testing

**Wrong approach:** Create synthetic test data (smiley.svg)
**Right approach:** Use actual working files (princesa.svg, claudia-turism.svg)

Real data reveals real constraints that synthetic examples can hide.

### 3. Document Tool Constraints Prominently

The OpenSCAD template documentation should include:

```
⚠️ CRITICAL REQUIREMENT: SVG Filled Shapes Only

OpenSCAD's import() function ONLY imports filled SVG paths.
Stroked paths (fill="none") are completely ignored.

Before using an SVG:
1. Open in Inkscape or Illustrator
2. Ensure all paths have fill colors (not just strokes)
3. Use "Stroke to Path" if needed to convert outlines
4. Verify with the PNG preview tool before exporting STL
```

### 4. The Value of Preview Tools

The STL preview renderer (`stl-to-png-preview.py`) was initially an afterthought but became the most valuable diagnostic tool. It revealed issues that successful file generation had hidden.

**Lesson:** Visual validation tools should be first-class citizens in the workflow, not optional extras.

## Updated Workflow

### Recommended Process

1. **Validate SVG Structure**
   ```sh
   # Check for filled shapes (not just strokes)
   grep 'fill="none"' input/raw/design.svg
   # If this returns results, the SVG needs conversion
   ```

2. **Process SVG** (if needed)
   ```sh
   ./scripts/svg-process-dark.py input/raw/design.svg input/processed/design-dark.svg
   ```

3. **Create PNG Preview** (verify transparency)
   ```sh
   ./scripts/svg-to-png-checkered.py input/processed/design-dark.svg
   ```

4. **Export STL** with proper parameters
   ```sh
   cd openscad
   openscad -o output.stl \
     -D svg_file='"../input/processed/design-dark.svg"' \
     -D target_width_mm=50 \
     -D source_width_mm=1280 \
     cortador.scad
   ```

5. **Render STL Preview** (CRITICAL validation step)
   ```sh
   ./scripts/stl-to-png-preview.py output.stl
   # Visually inspect to verify shape is correct
   ```

6. **If shape is wrong:** SVG has strokes, not fills. Convert in Inkscape:
   - Select all paths
   - Path → Stroke to Path
   - Save and retry from step 2

## Tools Created

All tools work and are properly tested:

1. **svg-process-dark.py** - Removes light background fills using lxml
2. **svg-to-png-checkered.py** - Creates PNG preview with checkered background (uses rsvg-convert)
3. **stl-to-png-preview.py** - Renders STL to PNG from isometric perspective
4. **cortador.scad** - Parameterized 3-layer cookie cutter template with scaling

## Key Takeaways

1. ✓ **Understand tool constraints before designing workflow**
2. ✓ **Visual validation is mandatory, not optional**
3. ✓ **Test with real data, not synthetic examples**
4. ✓ **Document constraints prominently in user-facing docs**
5. ✓ **Preview/diagnostic tools should be first-class citizens**

## Files Modified/Created

- `scripts/svg-process-dark.py` (new)
- `scripts/svg-to-png-checkered.py` (new, replaces .sh version)
- `scripts/stl-to-png-preview.py` (new)
- `openscad/cortador.scad` (updated: 3 layers, scaling, svg_file parameter)
- `docs/02-2026-01-31-svg-import-learnings.md` (this document)

## Next Steps

1. Update `openscad/cortador.scad` header with SVG filled shapes warning
2. Test complete workflow with princesa.svg (known working file)
3. Create filled version of smiley.svg for future testing
4. Consider adding SVG validation script that checks for stroked-only paths
