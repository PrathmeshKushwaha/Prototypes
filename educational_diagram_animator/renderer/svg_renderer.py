import os
from renderer.layout_engine import compute_vertical_layout

def generate_svg(diagram_json, output_file="outputs/diagrams/sample.svg"):
    """
    Generate SVG from diagram JSON.
    """
    nodes = diagram_json["nodes"]
    edges = diagram_json["edges"]

    layout = compute_vertical_layout(diagram_json)

    svg_width = 800
    svg_height = 200 + len(nodes) * 100  # dynamic height
    box_width = 200
    box_height = 60

    # Start SVG string
    svg_elements = [
        f'<svg width="{svg_width}" height="{svg_height}" xmlns="http://www.w3.org/2000/svg">'
    ]

    # Draw edges first (so they appear behind nodes)
    for edge in edges:
        from_node = layout[edge["from"]]
        to_node = layout[edge["to"]]

        # Line from center bottom of from_node to center top of to_node
        x1 = from_node["x"] + box_width / 2
        y1 = from_node["y"] + box_height
        x2 = to_node["x"] + box_width / 2
        y2 = to_node["y"]

        svg_elements.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                            f'style="stroke:black;stroke-width:2;marker-end:url(#arrow)"/>')

    # Define arrow marker
    svg_elements.append("""
    <defs>
      <marker id="arrow" markerWidth="10" markerHeight="10" refX="5" refY="5" orient="auto" markerUnits="strokeWidth">
        <path d="M0,0 L0,10 L10,5 z" fill="black" />
      </marker>
    </defs>
    """)

    # Draw nodes
    for node in nodes:
        x = layout[node["id"]]["x"]
        y = layout[node["id"]]["y"]
        label = node["label"]

        # Box
        svg_elements.append(f'<rect x="{x}" y="{y}" width="{box_width}" height="{box_height}" '
                            f'style="fill:#e0f7fa;stroke:black;stroke-width:2;rx:10;"/>')

        # Text (centered)
        text_x = x + box_width / 2
        text_y = y + box_height / 2 + 5  # vertical center approx
        svg_elements.append(f'<text x="{text_x}" y="{text_y}" text-anchor="middle" '
                            f'font-family="Arial" font-size="14">{label}</text>')

    # Close SVG
    svg_elements.append('</svg>')

    # Ensure output folder exists
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    # Write file
    with open(output_file, "w") as f:
        f.write("\n".join(svg_elements))

    return output_file
