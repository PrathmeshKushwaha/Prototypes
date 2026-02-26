"""
Interactive Web-Searching AI Agent
Using: HF smolagents + LiteLLMModel + Ollama (llama3.2)

Requirements:
- Ollama running at http://localhost:11434
- Model pulled: ollama pull llama3.2
- pip install smolagents litellm duckduckgo-search
"""

# ----------------------------
# 1. Imports
# ----------------------------

from smolagents import CodeAgent
from smolagents.models import LiteLLMModel
from smolagents import DuckDuckGoSearchTool


# ----------------------------
# 2. Confirm Model Being Used
# ----------------------------

MODEL_NAME = "llama3.2:3b"
print(f"\nStarting agent using model: {MODEL_NAME}\n")


# ----------------------------
# 3. Strong System Prompt
# ----------------------------

SYSTEM_PROMPT = """
You are a factual AI assistant.

Rules:
- If a question involves current events, prices, or unknown recent data,
  you MUST use DuckDuckGoSearchTool.
- Do not guess.
- Do not repeat reasoning.
- Stop once you have enough information.
- Provide a clean final answer.
"""


# ----------------------------
# 4. Initialize LiteLLM Model
# ----------------------------

model = LiteLLMModel(
    model_id="ollama/llama3.2:3b",   # REQUIRED prefix for LiteLLM
    api_base="http://localhost:11434",
    temperature=0.1,
    system_prompt=SYSTEM_PROMPT
)


# ----------------------------
# 5. Initialize Tools
# ----------------------------

search_tool = DuckDuckGoSearchTool()


# ----------------------------
# 6. Create Agent
# ----------------------------

agent = CodeAgent(
    model=model,
    tools=[search_tool],
    max_steps=5,      # Prevent infinite loops
    verbosity_level=1
)


# ----------------------------
# 7. Interactive Loop
# ----------------------------

while True:
    try:
        user_input = input("User: ").strip()

        # Exit condition
        if user_input.lower() in ["exit", "quit"]:
            print("\nExiting agent.\n")
            break

        if not user_input:
            continue

        print("\nAgent:\n")

        response = agent.run(user_input)

        print(response)
        print("\n" + "-"*60 + "\n")

    except Exception as e:
        print("\n[Error occurred]")
        print(str(e))
        print("You can try another question.\n")