# PLAN: Interactive Terminal App

## Objective

Create a user-friendly terminal app using InquirerPy that simplifies the 4-step workflow into a single interactive command.

## Features

**Core functionality:**
1. File picker with fuzzy search for SVG selection
2. Auto-detect SVG source width (eliminate manual calculation)
3. Interactive prompt for target width with validation
4. Progress indicators for each step
5. Preview display or file path output
6. Error handling with clear messages

**User experience:**
- Single command: `./terminal-app.py`
- Tab completion for file paths
- Arrow key navigation
- Visual progress bars
- Success/error summaries

## Implementation Design

**File:** `terminal-app.py` (new)

**Dependencies (PEP 723):**
```python
#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "InquirerPy>=0.3.4",
#   "rich>=13.7.0",
# ]
# ///
```

**Workflow integration:**
1. Use InquirerPy's `filepath()` for SVG file selection
2. Parse SVG to auto-detect source_width_mm (eliminate user confusion)
3. Use `number()` prompt for target_width_mm with validation
4. Use Rich's `Progress` for visual feedback during pipeline
5. Call existing scripts via subprocess (reuse, don't duplicate logic)

**Code structure:**
```python
# 1. Helper functions
def auto_detect_source_width(svg_path) -> float
def extract_shape_name(svg_path) -> str
def run_pipeline(shape_name, target_width, source_width) -> bool

# 2. Interactive prompts
svg_file = inquirer.filepath(...)
target_width = inquirer.number(...)
source_width = auto_detect_source_width(svg_file)

# 3. Execute pipeline
with Progress() as progress:
    # Run 4 steps with progress updates
    # Call existing scripts
```

**Key design decisions:**
- **Reuse existing scripts** - Don't duplicate svg-process.py logic
- **Auto-calculate source_width_mm** - Parse SVG width attribute
- **Rich for output** - Beautiful progress bars and formatting
- **InquirerPy for input** - File picker, fuzzy search, validation
- **Minimal dependencies** - Only InquirerPy + Rich (no heavy frameworks)

## SVG Auto-Detection Logic

**Parse SVG width attribute:**
```python
import xml.etree.ElementTree as ET

def auto_detect_source_width(svg_path: Path) -> float:
    """Auto-calculate source_width_mm from SVG width attribute"""
    tree = ET.parse(svg_path)
    root = tree.getroot()
    width = root.get('width', '100')

    # Handle different formats:
    # - width="128" (pixels) → convert using 72 DPI
    # - width="50mm" (explicit) → use directly
    # - width="50px" (explicit pixels) → convert using 72 DPI

    if 'mm' in width:
        return float(width.replace('mm', '').strip())
    else:
        # Remove 'px' suffix if present
        pixels = float(width.replace('px', '').strip())
        # OpenSCAD uses 72 DPI for unitless values
        return round(pixels / 72 * 25.4, 1)
```

**Example interaction:**
```
? Select SVG file: input/star/star.svg
✓ Auto-detected source width: 45.0mm
? Target width (mm): 50
✓ Shape name: star

[1/4] Processing SVG...           ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100%
[2/4] Generating SVG preview...   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100%
[3/4] Generating STL model...     ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100%
[4/4] Generating STL preview...   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100%

✓ Done! STL saved to: output/star/star.stl
  Preview: output/star/star-preview.png
```

## Error Handling

**Graceful failures:**
- SVG file not found → Show error, exit gracefully
- Invalid SVG format → Show parsing error with details
- subprocess failures → Capture stderr, show readable error
- Missing dependencies → uv auto-installs on first run
- Missing external tools (OpenSCAD, Inkscape) → Check and warn

## Files to Create

1. **terminal-app.py** (new)
   - Main interactive application
   - ~200-250 lines estimated
   - Handles all 4 workflow steps
   - Auto-detects SVG dimensions
   - Progress bars and error handling

## Files to Update (Documentation)

2. **README.md** - Add new section:
   - "Quick Start (Interactive Mode)" section after "Getting Started"
   - Show `./terminal-app.py` as the simple option
   - Keep manual workflow as "Advanced Usage"

3. **README.pt-BR.md** - Same translation update

4. **CLAUDE.md** - Add note about terminal-app.py:
   - Add after "## Python Scripts" section
   - Brief description of interactive mode
   - When to use terminal-app.py vs manual workflow

## chmod +x Consideration

**Answer:** YES, for `./terminal-app.py` execution
- Shebang requires execute permissions
- Alternative: Users can run `uv run --script terminal-app.py`
- Recommendation: Keep chmod +x requirement (documented in README)

**Update README setup instructions:**
```sh
chmod +x scripts/*.py terminal-app.py
```

## Implementation Steps

1. Create terminal-app.py with PEP 723 header
2. Implement SVG auto-detection function
3. Add InquirerPy prompts (file picker, number input)
4. Integrate pipeline execution with Rich progress bars
5. Add error handling
6. Test with existing SVG files
7. Make executable (chmod +x)
8. Update documentation (README.md, README.pt-BR.md, CLAUDE.md)

## Verification Checklist

- [ ] terminal-app.py has execute permissions
- [ ] Script runs without errors: `./terminal-app.py`
- [ ] File picker shows and navigates input/ directory
- [ ] Auto-detection correctly calculates source_width_mm
- [ ] Target width validation works (rejects negative/zero)
- [ ] All 4 pipeline steps execute successfully
- [ ] Progress bars display correctly
- [ ] Output files created in correct locations
- [ ] Error messages are clear and helpful
- [ ] Works with existing test SVGs (star, smiley, etc.)
- [ ] Documentation updated in all 3 files

## Design Philosophy

- Keep existing scripts unchanged (reuse via subprocess)
- Terminal app is a convenience wrapper, not a replacement
- Users can still use manual workflow if preferred
- Auto-detection eliminates confusing DPI calculations
- Single interactive command for beginners
