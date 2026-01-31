#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "typer>=0.9.0",
# ]
# ///

"""STL to PNG preview renderer using OpenSCAD.

Renders STL files to PNG images from a sensible isometric perspective.
Uses OpenSCAD's camera positioning for consistent, professional previews.

Usage examples:
  ./scripts/stl-to-png-preview.py output/cortador.stl
  ./scripts/stl-to-png-preview.py output/cortador.stl preview.png
  ./scripts/stl-to-png-preview.py output/cortador.stl --size 1024
  ./scripts/stl-to-png-preview.py output/cortador.stl --camera-angle 45
"""

import subprocess
import tempfile
from pathlib import Path
from typing import Optional
import math

import typer

app = typer.Typer()


def create_preview_scad(
    stl_path: Path,
    camera_distance: float = 200,
    camera_angle: float = 35,
    rotation_z: float = 45,
) -> str:
    """Generate OpenSCAD code for STL preview.

    Args:
        stl_path: Path to STL file
        camera_distance: Distance from origin (default: 200)
        camera_angle: Vertical angle in degrees (default: 35 for isometric-like view)
        rotation_z: Rotation around Z axis (default: 45)

    Returns:
        OpenSCAD code string
    """
    # Calculate camera position for isometric-like view
    angle_rad = math.radians(camera_angle)
    rot_rad = math.radians(rotation_z)

    cam_x = camera_distance * math.cos(angle_rad) * math.cos(rot_rad)
    cam_y = camera_distance * math.cos(angle_rad) * math.sin(rot_rad)
    cam_z = camera_distance * math.sin(angle_rad)

    scad_code = f'''// Auto-generated preview for {stl_path.name}
$fn = 64;

// Import and center the STL
import("{stl_path.absolute()}");

// Camera settings for preview
$vpr = [{camera_angle}, 0, {rotation_z}];
$vpt = [0, 0, 5];  // Look at point (adjust Z for cookie cutter height)
$vpd = {camera_distance};
'''
    return scad_code


def render_stl_preview(
    stl_path: Path,
    output_path: Path,
    width: int = 800,
    height: int = 600,
    camera_distance: float = 200,
    camera_angle: float = 35,
    rotation_z: float = 45,
    colorscheme: str = "Tomorrow Night",
):
    """Render STL file to PNG using OpenSCAD.

    Args:
        stl_path: Input STL file
        output_path: Output PNG file
        width: Image width in pixels
        height: Image height in pixels
        camera_distance: Camera distance from origin
        camera_angle: Vertical camera angle (degrees)
        rotation_z: Rotation around Z axis (degrees)
        colorscheme: OpenSCAD color scheme
    """
    # Generate OpenSCAD code
    scad_code = create_preview_scad(
        stl_path=stl_path,
        camera_distance=camera_distance,
        camera_angle=camera_angle,
        rotation_z=rotation_z,
    )

    # Write to temporary file
    with tempfile.NamedTemporaryFile(
        mode='w',
        suffix='.scad',
        delete=False
    ) as tmp:
        tmp.write(scad_code)
        tmp_scad = Path(tmp.name)

    try:
        # Render with OpenSCAD
        cmd = [
            'openscad',
            '--render',
            '--colorscheme', colorscheme,
            '--imgsize', f'{width},{height}',
            '-o', str(output_path),
            str(tmp_scad)
        ]

        result = subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True
        )

    finally:
        # Clean up temp file
        tmp_scad.unlink(missing_ok=True)


@app.command()
def main(
    input_stl: Path = typer.Argument(
        ...,
        help="Input STL file",
        exists=True,
        dir_okay=False
    ),
    output_png: Optional[Path] = typer.Argument(
        None,
        help="Output PNG file (default: {input}-preview.png)"
    ),
    width: int = typer.Option(
        800,
        "--width", "-w",
        help="Image width in pixels"
    ),
    height: int = typer.Option(
        600,
        "--height", "-h",
        help="Image height in pixels"
    ),
    size: Optional[int] = typer.Option(
        None,
        "--size", "-s",
        help="Set both width and height to this value (square image)"
    ),
    camera_distance: float = typer.Option(
        200,
        "--distance", "-d",
        help="Camera distance from origin"
    ),
    camera_angle: float = typer.Option(
        35,
        "--camera-angle", "-a",
        help="Vertical camera angle in degrees (35 = isometric-like)"
    ),
    rotation_z: float = typer.Option(
        45,
        "--rotation", "-r",
        help="Rotation around Z axis in degrees"
    ),
    colorscheme: str = typer.Option(
        "Tomorrow Night",
        "--colorscheme", "-c",
        help="OpenSCAD color scheme"
    ),
):
    """Render STL file to PNG preview from isometric-like perspective."""

    # Default output path
    if output_png is None:
        output_png = input_stl.parent / f"{input_stl.stem}-preview.png"

    # Handle square size option
    if size is not None:
        width = height = size

    try:
        render_stl_preview(
            stl_path=input_stl,
            output_path=output_png,
            width=width,
            height=height,
            camera_distance=camera_distance,
            camera_angle=camera_angle,
            rotation_z=rotation_z,
            colorscheme=colorscheme,
        )

        typer.echo(f"Rendered {input_stl} -> {output_png}")
        typer.echo(f"  Size: {width}×{height}")
        typer.echo(f"  Camera: angle={camera_angle}°, rotation={rotation_z}°, distance={camera_distance}")

    except subprocess.CalledProcessError as e:
        typer.echo(f"Error: OpenSCAD rendering failed: {e}", err=True)
        if e.stderr:
            typer.echo(e.stderr, err=True)
        raise typer.Exit(1)
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
