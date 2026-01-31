/*
 * Cookie Cutter Template - 3 Layers with Scaling
 *
 * ⚠️ CRITICAL REQUIREMENT: SVG FILLED SHAPES ONLY
 *
 * OpenSCAD's import() function ONLY imports filled SVG paths.
 * Stroked paths (fill="none") are completely IGNORED.
 *
 * Before using an SVG:
 * 1. Ensure all paths have fill colors (not just strokes)
 * 2. In Inkscape: Path → Stroke to Path (if needed)
 * 3. Verify with: ./scripts/stl-to-png-preview.py output.stl
 *
 * LAYER STRUCTURE:
 *   Base:  1mm height, 2.2mm offset, z=0mm
 *   Corpo: 6mm height, 1.2mm offset, z=1mm
 *   Corte: 3mm height, 0.6mm offset, z=7mm
 *   Total: 10mm (1cm)
 *
 * PARAMETERIZATION:
 *   svg_file: Input SVG filename (default: "contorno.svg")
 *   target_width_mm: Desired width (default: 50mm)
 *   source_width_mm: SVG's actual width when imported (MUST SET)
 *
 * SCALING INSTRUCTIONS:
 *
 * 1. Determine source_width_mm:
 *    a) If SVG has width="50mm": Use 50
 *    b) If SVG has width="128" (pixels):
 *       - OpenSCAD imports 1 SVG unit = 1mm
 *       - For smiley.svg (128×128): source_width_mm = 128
 *       - For princesa.svg (1280×1451): source_width_mm = 1280
 *    c) If only viewBox: Use viewBox width as mm (e.g., viewBox="0 0 128 128" → 128mm)
 *
 * 2. Set target_width_mm to desired final width (e.g., 50 for 5cm)
 *
 * 3. Scale factor is calculated automatically
 *
 * COMMAND LINE USAGE:
 *
 *   # Test with smiley.svg (simple test case)
 *   openscad -o smiley-test.stl \
 *     -D svg_file='"../input/raw/smiley.svg"' \
 *     -D target_width_mm=50 \
 *     -D source_width_mm=128 \
 *     cortador.scad
 *
 *   # Full cookie cutter with princesa.svg
 *   openscad -o princesa.stl \
 *     -D svg_file='"../input/processed/princesa-dark.svg"' \
 *     -D target_width_mm=50 \
 *     -D source_width_mm=1280 \
 *     cortador.scad
 *
 *   # Export individual layers
 *   openscad -o base.stl \
 *     -D svg_file='"../input/raw/smiley.svg"' \
 *     -D target_width_mm=50 \
 *     -D source_width_mm=128 \
 *     -D part='"base"' \
 *     cortador.scad
 *
 *   # Different sizes
 *   openscad -o large.stl \
 *     -D svg_file='"../input/raw/smiley.svg"' \
 *     -D target_width_mm=100 \
 *     -D source_width_mm=128 \
 *     cortador.scad
 */

// Cookie cutter - 3 layers (base + corpo + corte)
part = "all";  // Options: "all", "base", "corpo", "corte"

// Input SVG file (parameterizable)
svg_file = "contorno.svg";  // Default, can be overridden via -D

// Scaling parameters
target_width_mm = 50;
source_width_mm = 0;  // MUST SET
scale_factor = (source_width_mm > 0) ? target_width_mm / source_width_mm : 1;

// Validation
if (source_width_mm <= 0) {
    echo("ERROR: source_width_mm must be set to a positive value");
    echo("See instructions in header comments for how to determine this value");
}

// Layer dimensions
altura_base  = 1;   largura_base  = 2.2;
altura_corpo = 6;   largura_corpo = 1.2;
altura_corte = 3;   largura_corte = 0.6;

// Import with scaling
module contorno() {
    scale([scale_factor, scale_factor, 1])
        import(svg_file);
}

// Helper: create a segment at height z with given altura and largura (offset)
module segmento(z, altura, largura) {
    translate([0, 0, z])
        linear_extrude(height = altura)
            offset(delta = largura)
                contorno();
}

// Base layer (1mm height, 2.2mm offset, z=0mm)
module base() {
    segmento(0, altura_base, largura_base);
}

// Corpo layer (6mm height, 1.2mm offset, z=1mm)
module corpo() {
    segmento(altura_base, altura_corpo, largura_corpo);
}

// Corte layer (3mm height, 0.6mm offset, z=7mm)
module corte() {
    segmento(altura_base + altura_corpo, altura_corte, largura_corte);
}

// Conditional rendering
if (part == "base") {
    base();
} else if (part == "corpo") {
    corpo();
} else if (part == "corte") {
    corte();
} else if (part == "all") {
    union() {
        base();
        corpo();
        corte();
    }
}
