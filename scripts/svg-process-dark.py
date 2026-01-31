#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "lxml>=4.9.0",
#   "typer>=0.9.0",
# ]
# ///

"""SVG processor that removes light background fills.

Removes elements with light fill colors (default pattern: #F[0-9A-Fa-f]{5})
to create dark-mode compatible SVG files.

Usage examples:
  ./scripts/svg-process-dark.py input.svg output.svg
  ./scripts/svg-process-dark.py input.svg output.svg --pattern "^#F.*"
"""

import re
import sys
from pathlib import Path
from typing import Optional

import typer
from lxml import etree

app = typer.Typer()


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


@app.command()
def main(
    input_svg: Path = typer.Argument(..., help="Input SVG file", exists=True, dir_okay=False),
    output_svg: Path = typer.Argument(..., help="Output SVG file", dir_okay=False),
    fill_pattern: str = typer.Option(
        r"^#F[0-9A-Fa-f]{5}$",
        "--pattern", "-p",
        help="Regex pattern for fill colors to remove"
    ),
):
    """Remove light background fills from SVG file."""

    try:
        # Parse SVG
        parser = etree.XMLParser(remove_blank_text=False, strip_cdata=False)
        tree = etree.parse(str(input_svg), parser)

        # Remove light fills
        removed_count = remove_light_fills(tree, fill_pattern)

        # Write output
        tree.write(
            str(output_svg),
            encoding='utf-8',
            xml_declaration=True,
            pretty_print=True
        )

        typer.echo(f"Processed {input_svg} -> {output_svg}")
        typer.echo(f"Removed {removed_count} element(s) with light fills")

    except etree.XMLSyntaxError as e:
        typer.echo(f"Error: Invalid SVG file: {e}", err=True)
        raise typer.Exit(1)
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
