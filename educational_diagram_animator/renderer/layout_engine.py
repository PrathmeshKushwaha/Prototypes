def compute_vertical_layout(diagram_json):
    """
    Compute a simple top-to-bottom layout for diagram nodes.

    Returns:
        dict: node_id -> {x, y}
    """
    nodes = diagram_json["nodes"]

    canvas_width = 800
    box_width = 200
    start_y = 50
    vertical_spacing = 100

    x_position = (canvas_width - box_width) // 2

    layout = {}

    for index, node in enumerate(nodes):
        node_id = node["id"]
        y_position = start_y + index * vertical_spacing
        layout[node_id] = {
            "x": x_position,
            "y": y_position
        }

    return layout
