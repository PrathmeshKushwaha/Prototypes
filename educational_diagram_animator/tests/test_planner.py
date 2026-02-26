from planner.diagram_planner import generate_diagram_json

class DummyLLM:
    def generate(self, system_prompt, user_prompt, temperature):
        return """
        {
          "title": "Test Diagram",
          "layout": "left_to_right",
          "nodes": [
            {"id": "a", "label": "A", "type": "box"},
            {"id": "b", "label": "B", "type": "box"}
          ],
          "edges": [{"from": "a", "to": "b", "label": ""}],
          "animation": {"type": "flow", "order": ["a", "b"]}
        }
        """

def test_planner():
    llm = DummyLLM()
    data = generate_diagram_json(llm, "test")
    assert data["title"] == "Test Diagram"
