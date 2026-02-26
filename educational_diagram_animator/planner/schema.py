REQUIRED_KEYS = {"title", "layout", "nodes", "edges", "animation"}

def validate_diagram_json(data: dict):
    if not REQUIRED_KEYS.issubset(data.keys()):
        raise ValueError("Missing required top-level keys")

    node_ids = set()
    for node in data["nodes"]:
        if "id" not in node or "label" not in node or "type" not in node:
            raise ValueError("Invalid node structure")
        node_ids.add(node["id"])

    for edge in data["edges"]:
        if edge["from"] not in node_ids or edge["to"] not in node_ids:
            raise ValueError("Edge references unknown node")

    for anim_id in data["animation"]["order"]:
        if anim_id not in node_ids:
            raise ValueError("Animation order references unknown node")
