#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "Pillow>=10.0.0",
#   "typer>=0.9.0",
# ]
# ///

"""SVG to PNG converter with checkered background.

Converts SVG files to PNG with a checkered background pattern to visualize
transparency. Extracts dimensions from SVG width/height or viewBox attributes.
Uses rsvg-convert for SVG rendering.

Usage examples:
  ./scripts/svg-to-png-checkered.py input.svg
  ./scripts/svg-to-png-checkered.py input.svg output.png
  ./scripts/svg-to-png-checkered.py input.svg --width 1024
  ./scripts/svg-to-png-checkered.py input.svg --dpi 300
  ./scripts/svg-to-png-checkered.py input.svg --tile-size 40 --color-b "#999999"
"""

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional, Tuple
from io import BytesIO
import re
import sys
import subprocess
import tempfile

import typer
from PIL import Image, ImageDraw, ImageColor

app = typer.Typer()


def extract_dimensions(svg_path: Path, dpi: int = 96) -> Tuple[int, int]:
    """Extract width and height from SVG file.

    Args:
        svg_path: Path to SVG file
        dpi: DPI for unit conversions (default: 96)

    Returns:
        Tuple of (width_px, height_px)

    Raises:
        ValueError: If dimensions cannot be determined
    """
    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()

        # Handle SVG namespace
        ns = {'svg': 'http://www.w3.org/2000/svg'}
        if root.tag == '{http://www.w3.org/2000/svg}svg':
            svg_elem = root
        else:
            svg_elem = root.find('svg:svg', ns) or root

        # Try to get width and height attributes
        width_attr = svg_elem.get('width')
        height_attr = svg_elem.get('height')

        def parse_dimension(value: str, dpi: int) -> float:
            """Parse dimension value with unit support."""
            if not value:
                return None

            # Remove whitespace
            value = value.strip()

            # Parse number and unit
            match = re.match(r'^([\d.]+)([a-z%]*)$', value, re.IGNORECASE)
            if not match:
                return None

            number = float(match.group(1))
            unit = match.group(2).lower() or 'px'

            # Convert to pixels
            if unit == 'px':
                return number
            elif unit == 'mm':
                return number * dpi / 25.4
            elif unit == 'cm':
                return number * dpi / 2.54
            elif unit == 'in':
                return number * dpi
            elif unit == 'pt':
                return number * dpi / 72
            elif unit == 'pc':
                return number * dpi / 6
            else:
                # Unknown unit, treat as pixels
                return number

        width_px = parse_dimension(width_attr, dpi) if width_attr else None
        height_px = parse_dimension(height_attr, dpi) if height_attr else None

        if width_px is not None and height_px is not None:
            return (int(width_px), int(height_px))

        # Fall back to viewBox
        viewbox = svg_elem.get('viewBox')
        if viewbox:
            parts = viewbox.strip().split()
            if len(parts) == 4:
                vb_width = float(parts[2])
                vb_height = float(parts[3])
                return (int(vb_width), int(vb_height))

        # No dimensions found
        raise ValueError(
            "SVG has no width/height or viewBox. Fix the SVG or use --width/--height"
        )

    except ET.ParseError as e:
        raise ValueError(f"Invalid SVG file: {e}")


def create_checkered_background(
    width: int,
    height: int,
    tile_size: int = 20,
    square_size: Optional[int] = None,
    color_a: str = "#ffffff",
    color_b: str = "#cccccc",
) -> Image.Image:
    """Create checkered background pattern.

    Args:
        width: Image width in pixels
        height: Image height in pixels
        tile_size: Size of each tile (default: 20)
        square_size: Size of colored squares within tile (default: tile_size//2)
        color_a: Primary color (default: white)
        color_b: Secondary color (default: light gray)

    Returns:
        PIL Image with checkered pattern
    """
    if square_size is None:
        square_size = tile_size // 2

    # Create image
    img = Image.new('RGB', (width, height), color_a)
    draw = ImageDraw.Draw(img)

    # Parse colors
    try:
        rgb_a = ImageColor.getrgb(color_a)
        rgb_b = ImageColor.getrgb(color_b)
    except ValueError as e:
        raise ValueError(f"Invalid color: {e}")

    # Draw checkered pattern
    for y in range(0, height, tile_size):
        for x in range(0, width, tile_size):
            # Top-left square
            draw.rectangle(
                [x, y, x + square_size - 1, y + square_size - 1],
                fill=rgb_b
            )
            # Bottom-right square
            draw.rectangle(
                [x + square_size, y + square_size,
                 x + tile_size - 1, y + tile_size - 1],
                fill=rgb_b
            )

    return img


def svg_to_png_with_checkered(
    svg_path: Path,
    output_path: Path,
    width: Optional[int] = None,
    height: Optional[int] = None,
    dpi: int = 96,
    tile_size: int = 20,
    square_size: Optional[int] = None,
    color_a: str = "#ffffff",
    color_b: str = "#cccccc",
):
    """Convert SVG to PNG with checkered background.

    Args:
        svg_path: Input SVG file
        output_path: Output PNG file
        width: Override width (preserves aspect ratio if height not provided)
        height: Override height (preserves aspect ratio if width not provided)
        dpi: DPI for rendering (default: 96)
        tile_size: Checkered pattern tile size (default: 20)
        square_size: Size of colored squares within tile
        color_a: Primary checkered color
        color_b: Secondary checkered color
    """
    # Extract or use provided dimensions
    if width is None and height is None:
        svg_width, svg_height = extract_dimensions(svg_path, dpi)
    elif width is not None and height is not None:
        svg_width, svg_height = width, height
    else:
        # One dimension provided - extract original to preserve aspect ratio
        orig_width, orig_height = extract_dimensions(svg_path, dpi)
        aspect_ratio = orig_width / orig_height

        if width is not None:
            svg_width = width
            svg_height = int(width / aspect_ratio)
        else:  # height is not None
            svg_height = height
            svg_width = int(height * aspect_ratio)

    # Render SVG to PNG using rsvg-convert
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
        tmp_path = tmp.name

    try:
        # Call rsvg-convert
        cmd = [
            'rsvg-convert',
            '--dpi-x', str(dpi),
            '--dpi-y', str(dpi),
            '--width', str(svg_width),
            '--height', str(svg_height),
            '--output', tmp_path,
            str(svg_path)
        ]
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)

        # Open PNG with PIL
        png_image = Image.open(tmp_path)
        if png_image.mode != 'RGBA':
            png_image = png_image.convert('RGBA')

        # Create checkered background
        background = create_checkered_background(
            svg_width,
            svg_height,
            tile_size=tile_size,
            square_size=square_size,
            color_a=color_a,
            color_b=color_b,
        )

        # Composite PNG over checkered background
        background.paste(png_image, (0, 0), png_image)

        # Save output
        background.save(output_path, 'PNG')

    finally:
        # Clean up temp file
        Path(tmp_path).unlink(missing_ok=True)


@app.command()
def main(
    input_svg: Path = typer.Argument(
        ...,
        help="Input SVG file",
        exists=True,
        dir_okay=False
    ),
    output_png: Optional[Path] = typer.Argument(
        None,
        help="Output PNG file (default: {input}-preview.png)"
    ),
    width: Optional[int] = typer.Option(
        None,
        "--width", "-w",
        help="Override width (preserves aspect ratio if height not provided)"
    ),
    height: Optional[int] = typer.Option(
        None,
        "--height", "-h",
        help="Override height (preserves aspect ratio if width not provided)"
    ),
    dpi: int = typer.Option(
        96,
        "--dpi",
        help="DPI for rendering"
    ),
    tile_size: int = typer.Option(
        20,
        "--tile-size",
        help="Checkered pattern tile size"
    ),
    square_size: Optional[int] = typer.Option(
        None,
        "--square-size",
        help="Size of colored squares within tile (default: tile_size/2)"
    ),
    color_a: str = typer.Option(
        "#ffffff",
        "--color-a",
        help="Primary checkered color"
    ),
    color_b: str = typer.Option(
        "#cccccc",
        "--color-b",
        help="Secondary checkered color"
    ),
):
    """Convert SVG to PNG with checkered background for transparency visualization."""

    # Default output path
    if output_png is None:
        output_png = input_svg.parent / f"{input_svg.stem}-preview.png"

    try:
        svg_to_png_with_checkered(
            svg_path=input_svg,
            output_path=output_png,
            width=width,
            height=height,
            dpi=dpi,
            tile_size=tile_size,
            square_size=square_size,
            color_a=color_a,
            color_b=color_b,
        )

        typer.echo(f"Converted {input_svg} -> {output_png}")

    except ValueError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
