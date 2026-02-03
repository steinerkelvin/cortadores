# Shape Cutter Generator

Generate custom 3D-printable shape cutters from SVG images. Simple SVG → OpenSCAD → STL pipeline.

*Versão em português disponível em [README.pt-BR.md](README.pt-BR.md)*

## Overview

This tool converts SVG vector graphics into 3D models (STL files) ready for 3D printing. Perfect for creating custom shape cutters with your own designs.

**What it does:**
- Takes your SVG file (logos, drawings, shapes)
- Converts strokes to fills (OpenSCAD requirement)
- Generates a 3-layer shape cutter structure
- Exports ready-to-print STL files

## Windows Setup (WSL 2)

### Prerequisites

- Windows 10 version 2004 or later, OR Windows 11
- Administrator access to your computer

### Step 1: Enable WSL 2

Open **PowerShell as Administrator** (right-click Start menu → Windows PowerShell (Admin)) and run:

```sh
wsl --install
```

This will:
- Enable WSL 2
- Install Ubuntu 22.04 LTS (default)
- Set up the Linux subsystem

**Restart your computer** when prompted.

### Step 2: Set Up Ubuntu

After restart, launch Ubuntu:

1. Open the Start menu and search for "Ubuntu" or "Ubuntu 22.04 LTS"
2. Click to launch (first launch will take a few minutes to complete setup)

Ubuntu will then prompt you to:

1. Create a username (lowercase, no spaces)
2. Create a password (you won't see it as you type)
3. Confirm password

Wait for installation to complete.

### Step 3: Update Ubuntu

In the Ubuntu terminal, run:

```sh
sudo apt update
sudo apt upgrade -y
```

### Step 4: Install Required Tools

Install OpenSCAD, Inkscape, and image processing tools:

```sh
sudo apt install -y openscad inkscape librsvg2-bin python3 python3-pip
```

Install `uv` (Python package runner):

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Close and reopen the Ubuntu terminal for `uv` to be available.

### Step 5: Verify Installation

Check that tools are installed:

```sh
openscad --version
inkscape --version
rsvg-convert --version
uv --version
```

You should see version numbers for each tool.

## Getting Started

### Clone or Download the Project

In your Ubuntu terminal:

```sh
cd ~
git clone <repository-url>
cd cortadores
```

Or download and extract the ZIP file to your home directory.

### Make Scripts Executable

```sh
chmod +x scripts/*.py
```

## Complete Workflow

### 1. Process Your SVG

Place your SVG file in `projects/shape-name/shape-name.svg`, then convert strokes to fills and remove light backgrounds:

```sh
./scripts/svg-process.py \
  projects/shape-name/shape-name.svg \
  projects/shape-name/shape-name-processed.svg
```

**Why this matters:** OpenSCAD only imports filled paths. Stroked paths are invisible.

### 2. Preview Your Processed SVG (Optional)

Create a preview with transparent background visualization:

```sh
./scripts/svg-to-png-checkered.py \
  projects/shape-name/shape-name-processed.svg \
  projects/shape-name/shape-name-processed.png
```

Open the PNG to verify your design looks correct. This step is optional.

### 3. Generate the STL File

Navigate to the OpenSCAD directory and export:

```sh
cd openscad
openscad -o ../projects/shape-name/shape-name.stl \
  -D svg_file='"../projects/shape-name/shape-name-processed.svg"' \
  -D target_width_mm=50 \
  -D source_width_mm=45 \
  cortador.scad
```

**Important parameters:**
- `target_width_mm`: Desired shape cutter width in millimeters (e.g., 50 = 5cm wide)
- `source_width_mm`: SVG's width as OpenSCAD interprets it
  - For unitless SVG pixels: `source_width_mm = pixels / 72 * 25.4`
  - Example: `width="128"` → `source_width_mm=45`
  - If SVG has units (`width="50mm"`), use that value directly

### 4. Preview the STL Model

Return to project root and render a preview:

```sh
cd ..
./scripts/stl-to-png-preview.py \
  projects/shape-name/shape-name.stl \
  projects/shape-name/shape-name-preview.png
```

**This step is mandatory** - it verifies the STL imported correctly before printing.

## Troubleshooting

### "Command not found" errors

**Solution:** Verify tools are installed with `which openscad` or `which inkscape`. If missing, reinstall using apt commands above.

### "Permission denied" when running scripts

**Solution:** Make scripts executable:

```sh
chmod +x scripts/*.py
```

### WSL can't find my files

**Tip:** Work in your Linux home directory (`~/cortadores`), not Windows paths (`/mnt/c/Users/...`). This avoids permission and path issues.

### STL shows wrong shape or missing features

**Cause:** SVG uses strokes instead of fills.

**Solution:** Run `svg-process.py` - it automatically converts strokes to fills.

### STL is wrong size

**Cause:** Incorrect `source_width_mm` calculation.

**Solution:** For unitless SVG pixels, use: `source_width_mm = svg_pixel_width / 72 * 25.4`

### STL shows only a rectangle

**Cause:** Light background blocking the design.

**Solution:** Run `svg-process.py` - it automatically removes light fills.

## Project Structure

```
projects/{shape-name}/
  ├── {shape-name}.svg              # Original SVG file
  ├── {shape-name}-processed.svg    # Processed (fills only, no light backgrounds)
  ├── {shape-name}.stl              # Final 3D model for printing
  └── {shape-name}-preview.png      # STL preview render

openscad/
  └── cortador.scad                 # 3D model template

scripts/
  ├── svg-process.py                # Convert strokes + remove backgrounds
  ├── svg-to-png-checkered.py       # Create SVG preview (optional)
  └── stl-to-png-preview.py         # Create STL preview

docs/
  └── openscad/
      └── svg-import.md             # Technical reference
```

## Additional Documentation

- **CLAUDE.md** - Detailed workflow reference and technical constraints
- **docs/openscad/svg-import.md** - SVG import requirements and DPI conversion details

## Support

For technical details about OpenSCAD SVG import constraints, see `docs/openscad/svg-import.md`.

For the complete workflow with advanced options, see `CLAUDE.md`.
