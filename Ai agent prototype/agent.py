import os
from huggingface_hub import InferenceClient
from tools import MyCalculator

# Use a confirmed Chat-compatible model
client = InferenceClient(api_key="")
calc = MyCalculator()
allowed = calc.get_allowed_actions()

system_instructions = f"""You are a function-routing agent. 
Available functions: {allowed}.
Rules:
1. If the request matches a function, reply ONLY with: ACTION: function_name(arg1, arg2)
2. If the request cannot be fulfilled by available functions, reply ONLY with: INVALID
"""

def run_agent(user_prompt):
    try:
        response = client.chat.completions.create(
            model="meta-llama/Llama-3.2-3B-Instruct",
            messages=[
                {"role": "system", "content": system_instructions},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=50
        )
        
        output = response.choices[0].message.content.strip()

        if "ACTION:" in output:
            # Basic parsing logic
            call = output.split("ACTION:")[1].strip()
            name, params = call.split("(")
            args = params.replace(")", "").split(",")
            
            if hasattr(calc, name):
                result = getattr(calc, name)(*args)
                print(f"Agent Action: {name} | Result: {result}")
            else:
                print("Error: Model attempted to call an undefined function.")
        else:
            print(f"Access Denied: I can only perform: {allowed}")
            
    except Exception as e:
        print(f"System Error: {e}")

# Test Runs
run_agent("Multiply 5 by 12")
run_agent("Tell me a joke")