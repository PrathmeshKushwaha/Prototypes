import os
from xml.dom import minidom
from PIL import Image, ImageDraw, ImageFont
import cairosvg

def svg_to_png(svg_file, png_file):
    """Convert SVG to PNG using CairoSVG"""
    cairosvg.svg2png(url=svg_file, write_to=png_file)

def generate_animation_frames(svg_file, diagram_json, output_dir="outputs/frames/"):
    """
    Generate frames for flow animation.
    Each node appears sequentially.
    """
    os.makedirs(output_dir, exist_ok=True)

    animation_order = diagram_json["animation"]["order"]

    for i in range(1, len(animation_order)+1):
        frame_svg_file = os.path.join(output_dir, f"frame_{i:03d}.svg")
        frame_png_file = os.path.join(output_dir, f"frame_{i:03d}.png")

        # Load original SVG
        doc = minidom.parse(svg_file)
        svg_elements = doc.getElementsByTagName('rect')

        # Hide all nodes after i-th
        for idx, rect in enumerate(svg_elements):
            node_id = diagram_json["nodes"][idx]["id"]
            if node_id not in animation_order[:i]:
                rect.setAttribute("style", "display:none;")
        # Hide edges connected to hidden nodes
        line_elements = doc.getElementsByTagName('line')
        for line in line_elements:
            from_id = diagram_json["edges"][line_elements.index(line)]["from"]
            to_id = diagram_json["edges"][line_elements.index(line)]["to"]
            if from_id not in animation_order[:i] or to_id not in animation_order[:i]:
                line.setAttribute("style", "display:none;")

        # Write temporary frame SVG
        with open(frame_svg_file, "w") as f:
            f.write(doc.toxml())

        # Convert to PNG
        svg_to_png(frame_svg_file, frame_png_file)

    return output_dir
