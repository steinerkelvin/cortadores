#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "lxml>=4.9.0",
#   "typer>=0.9.0",
# ]
# ///

"""SVG processor for OpenSCAD cookie cutter workflow.

Processes SVG files to make them compatible with OpenSCAD import:
1. Converts stroked paths to filled paths (using Inkscape CLI)
2. Removes light background fills that would block the design

CRITICAL: OpenSCAD only imports FILLED paths. Stroked paths (fill="none")
are completely ignored. This script automates the conversion.

Usage examples:
  ./scripts/svg-process.py input.svg output-processed.svg
  ./scripts/svg-process.py input.svg output.svg --skip-stroke-convert
  ./scripts/svg-process.py input.svg output.svg --fill-pattern "^#F.*"
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional, Dict

import typer
from lxml import etree

app = typer.Typer()


def convert_strokes_to_paths(input_path: Path, output_path: Path) -> bool:
    """Convert stroked paths to filled paths using Inkscape CLI.

    Args:
        input_path: Input SVG file
        output_path: Output SVG file

    Returns:
        True if conversion succeeded, False otherwise
    """
    inkscape_path = shutil.which("inkscape")
    if not inkscape_path:
        typer.echo("Warning: Inkscape not found. Skipping stroke-to-path conversion.", err=True)
        typer.echo("Install with: brew install inkscape", err=True)
        return False

    # Inkscape actions to select all and convert strokes to paths
    actions = "select-all:all;object-stroke-to-path"

    try:
        result = subprocess.run(
            [
                inkscape_path,
                "--actions", actions,
                "--export-filename", str(output_path),
                str(input_path),
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )

        if result.returncode != 0:
            typer.echo(f"Warning: Inkscape failed: {result.stderr}", err=True)
            return False

        return True

    except subprocess.TimeoutExpired:
        typer.echo("Warning: Inkscape timed out", err=True)
        return False
    except Exception as e:
        typer.echo(f"Warning: Inkscape error: {e}", err=True)
        return False


def remove_light_fills(svg_tree: etree._ElementTree, fill_pattern: str) -> int:
    """Remove elements with fill colors matching the pattern.

    Args:
        svg_tree: Parsed SVG element tree
        fill_pattern: Regex pattern for fill colors to remove

    Returns:
        Number of elements removed
    """
    pattern = re.compile(fill_pattern)
    root = svg_tree.getroot()
    removed_count = 0

    # Find all elements in the SVG
    for element in root.iter():
        should_remove = False

        # Check fill attribute
        fill_attr = element.get('fill')
        if fill_attr and pattern.match(fill_attr):
            should_remove = True

        # Check style attribute for fill property
        style_attr = element.get('style')
        if style_attr:
            # Parse style properties
            style_props = {}
            for prop in style_attr.split(';'):
                prop = prop.strip()
                if ':' in prop:
                    key, value = prop.split(':', 1)
                    style_props[key.strip()] = value.strip()

            # Check if fill property matches pattern
            if 'fill' in style_props and pattern.match(style_props['fill']):
                should_remove = True

        # Remove element if it matches
        if should_remove:
            parent = element.getparent()
            if parent is not None:
                parent.remove(element)
                removed_count += 1

    return removed_count


def extract_svg_dimensions(svg_path: Path) -> Optional[Dict]:
    """Extract SVG dimensions and calculate source_width_mm for OpenSCAD.

    Args:
        svg_path: Path to SVG file

    Returns:
        Dict with keys:
        - width_value: Numeric width value
        - height_value: Numeric height value
        - width_unit: Unit string ('px', 'mm', 'in', etc.) or None for unitless
        - height_unit: Unit string or None
        - has_explicit_units: Whether width/height have explicit units
        - source_width_mm: Calculated width for OpenSCAD (72 DPI for unitless)
        - source_height_mm: Calculated height for OpenSCAD (72 DPI for unitless)

        Returns None if dimensions cannot be determined
    """
    try:
        parser = etree.XMLParser(remove_blank_text=False)
        tree = etree.parse(str(svg_path), parser)
        root = tree.getroot()

        # Get width and height attributes
        width_attr = root.get('width')
        height_attr = root.get('height')

        def parse_dimension(value: str) -> tuple:
            """Parse dimension value and return (number, unit)."""
            if not value:
                return None, None

            value = value.strip()
            match = re.match(r'^([\d.]+)([a-z%]*)$', value, re.IGNORECASE)
            if not match:
                return None, None

            number = float(match.group(1))
            unit = match.group(2).lower() or None  # None means unitless (pixels)
            return number, unit

        width_value, width_unit = parse_dimension(width_attr) if width_attr else (None, None)
        height_value, height_unit = parse_dimension(height_attr) if height_attr else (None, None)

        # If no width/height, try viewBox
        if width_value is None or height_value is None:
            viewbox = root.get('viewBox')
            if viewbox:
                parts = viewbox.strip().split()
                if len(parts) == 4:
                    width_value = float(parts[2])
                    height_value = float(parts[3])
                    # viewBox is always unitless
                    width_unit = None
                    height_unit = None

        if width_value is None or height_value is None:
            return None

        # Determine if units are explicit
        has_explicit_units = width_unit is not None or height_unit is not None

        # Calculate source_width_mm for OpenSCAD (72 DPI for unitless)
        def to_mm(value: float, unit: Optional[str]) -> float:
            """Convert dimension to millimeters."""
            if unit is None or unit == 'px':
                # Unitless or explicit pixels: use 72 DPI conversion
                return value / 72 * 25.4
            elif unit == 'mm':
                return value
            elif unit == 'cm':
                return value * 10
            elif unit == 'in':
                return value * 25.4
            elif unit == 'pt':
                return value / 72 * 25.4
            elif unit == 'pc':
                return value / 6 * 25.4
            else:
                # Unknown unit, treat as pixels
                return value / 72 * 25.4

        source_width_mm = to_mm(width_value, width_unit)
        source_height_mm = to_mm(height_value, height_unit)

        return {
            'width_value': width_value,
            'height_value': height_value,
            'width_unit': width_unit or 'px',
            'height_unit': height_unit or 'px',
            'has_explicit_units': has_explicit_units,
            'source_width_mm': round(source_width_mm),
            'source_height_mm': round(source_height_mm),
        }

    except Exception:
        return None


def has_stroked_paths(svg_path: Path) -> bool:
    """Check if SVG contains paths with stroke but no fill.

    Args:
        svg_path: Path to SVG file

    Returns:
        True if SVG has stroked-only paths that would be ignored by OpenSCAD
    """
    try:
        parser = etree.XMLParser(remove_blank_text=False)
        tree = etree.parse(str(svg_path), parser)
        root = tree.getroot()

        for element in root.iter():
            # Check for stroke attribute
            has_stroke = element.get('stroke') is not None

            # Check fill - "none" or missing means no fill
            fill = element.get('fill')
            no_fill = fill in (None, 'none', 'transparent')

            # Check style attribute
            style = element.get('style', '')
            if 'stroke' in style and ('fill:none' in style or 'fill' not in style):
                return True

            if has_stroke and no_fill:
                return True

        return False

    except Exception:
        return False


@app.command()
def main(
    input_svg: Path = typer.Argument(..., help="Input SVG file", exists=True, dir_okay=False),
    output_svg: Path = typer.Argument(..., help="Output SVG file", dir_okay=False),
    fill_pattern: str = typer.Option(
        r"^#F[0-9A-Fa-f]{5}$",
        "--pattern", "-p",
        help="Regex pattern for fill colors to remove"
    ),
    skip_stroke_convert: bool = typer.Option(
        False,
        "--skip-stroke-convert",
        help="Skip stroke-to-path conversion (only remove light fills)"
    ),
    skip_fill_removal: bool = typer.Option(
        False,
        "--skip-fill-removal",
        help="Skip light fill removal (only convert strokes)"
    ),
):
    """Process SVG for OpenSCAD cookie cutter workflow.

    Converts stroked paths to filled paths and removes light background fills.
    """

    # Check for stroked paths
    if not skip_stroke_convert:
        if has_stroked_paths(input_svg):
            typer.echo(f"Detected stroked paths in {input_svg}")
        else:
            typer.echo(f"No stroked-only paths detected in {input_svg}")

    # Step 1: Convert strokes to paths (if not skipped)
    working_file = input_svg

    if not skip_stroke_convert:
        with tempfile.NamedTemporaryFile(suffix='.svg', delete=False) as tmp:
            tmp_path = Path(tmp.name)

        typer.echo("Converting strokes to paths with Inkscape...")
        if convert_strokes_to_paths(input_svg, tmp_path):
            working_file = tmp_path
            typer.echo("Stroke-to-path conversion complete")
        else:
            typer.echo("Stroke conversion skipped (Inkscape unavailable or failed)")
            # Copy input to temp file for next step
            shutil.copy(input_svg, tmp_path)
            working_file = tmp_path

    # Step 2: Remove light fills (if not skipped)
    try:
        parser = etree.XMLParser(remove_blank_text=False, strip_cdata=False)
        tree = etree.parse(str(working_file), parser)

        removed_count = 0
        if not skip_fill_removal:
            removed_count = remove_light_fills(tree, fill_pattern)
            typer.echo(f"Removed {removed_count} element(s) with light fills")

        # Write output
        tree.write(
            str(output_svg),
            encoding='utf-8',
            xml_declaration=True,
            pretty_print=True
        )

        typer.echo(f"Processed: {input_svg} -> {output_svg}")

        # Extract and report dimensions
        dims = extract_svg_dimensions(output_svg)
        if dims:
            typer.echo("")
            typer.echo("SVG Dimensions:")
            if dims['has_explicit_units']:
                typer.echo(f"  Size: {dims['width_value']}{dims['width_unit']} × {dims['height_value']}{dims['height_unit']}")
                typer.echo(f"  Recommended source_width_mm: {dims['source_width_mm']}")
            else:
                typer.echo(f"  Size: {int(dims['width_value'])} × {int(dims['height_value'])} px (unitless)")
                typer.echo(f"  Recommended source_width_mm: {dims['source_width_mm']}")
                typer.echo(f"  (calculated via 72 DPI: {int(dims['width_value'])} / 72 * 25.4)")

        # Cleanup temp file if created
        if working_file != input_svg and working_file.exists():
            working_file.unlink()

    except etree.XMLSyntaxError as e:
        typer.echo(f"Error: Invalid SVG file: {e}", err=True)
        raise typer.Exit(1)
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
