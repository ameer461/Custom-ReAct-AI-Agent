
import json

from llm import generate_response
from tools import math_tool, api_tool
from reflection import reflect_on_error, MAX_RETRIES, extract_json


def execute_action(action):

    action_type = action.get("action")

    try:

        if action_type == "math_tool":

            operation = action.get("operation")
            a = action.get("a")
            b = action.get("b")

            if operation not in ["add", "subtract", "multiply", "divide"]:
                raise ValueError("Invalid math operation")

            if not isinstance(a, (int, float)) or isinstance(a, bool):
                raise ValueError("Invalid first number")

            if not isinstance(b, (int, float)) or isinstance(b, bool):
                raise ValueError("Invalid second number")

            return math_tool(operation, a, b)

        elif action_type == "api_tool":

            return api_tool()

        else:

            return {
                "success": False,
                "error": "Unknown or unsupported action"
            }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


def run_agent(user_query):

    steps = []

    print("\n--- THOUGHT ---")

    prompt = f"""
You are a ReAct AI agent.

User Query: {user_query}

Available tools:

1. math_tool:
   Operations: add, subtract, multiply, divide
   Inputs: operation, a, b

2. api_tool:
   No inputs required.
   Fetches Python GitHub repository information.

Decide what to do.

Return ONLY valid JSON.

For math:
{{
    "action": "math_tool",
    "operation": "multiply",
    "a": 10,
    "b": 5
}}

For API:
{{
    "action": "api_tool"
}}

If no tool is needed:
{{
    "action": "final",
    "answer": "Your answer here"
}}
"""

    response = generate_response(prompt)

    if not response["success"]:

        return {
            "success": False,
            "error": response["error"],
            "steps": steps
        }

    try:

        decision = extract_json(response["response"])

    except (ValueError, json.JSONDecodeError):

        return {
            "success": False,
            "error": "Gemini returned invalid JSON",
            "steps": steps
        }

    print("Thought:", decision)

    steps.append({
        "type": "Thought",
        "content": decision
    })

    if decision.get("action") == "final":

        return {
            "success": True,
            "answer": decision.get("answer", ""),
            "steps": steps
        }

    action = decision

    # Initial execution + maximum 2 retries
    for attempt in range(MAX_RETRIES + 1):

        print(f"\n--- ACTION (Attempt {attempt + 1}) ---")

        steps.append({
            "type": "Action",
            "content": action,
            "attempt": attempt + 1
        })

        result = execute_action(action)

        print("Tool Result:", result)

        if result["success"]:

            print("\n--- OBSERVATION ---")

            steps.append({
                "type": "Observation",
                "content": result
            })

            observation_prompt = f"""
User Query: {user_query}

Tool Result:
{json.dumps(result)}

Important Rules:
1. Use the exact result returned by the tool.
2. Never change, modify, or invent numerical results.
3. If the tool returns a number, include that exact number in your answer.
4. Explain the result clearly to the user.
5. Return the final answer only.
"""

            final_response = generate_response(observation_prompt)

            if final_response["success"]:

                return {
                    "success": True,
                    "answer": final_response["response"],
                    "steps": steps
                }

            return {
                "success": False,
                "error": final_response["error"],
                "steps": steps
            }

        # Tool execution failed
        error = result["error"]

        print("\n--- REFLECTION ---")
        print("Error:", error)

        steps.append({
            "type": "Reflection",
            "content": {
                "error": error
            }
        })

        if attempt >= MAX_RETRIES:

            return {
                "success": False,
                "error": "Maximum retry limit reached: " + error,
                "steps": steps
            }

        reflection_result = reflect_on_error(
            user_query,
            action,
            error
        )

        if not reflection_result["success"]:

            return {
                "success": False,
                "error": reflection_result["error"],
                "steps": steps
            }

        reflection_decision = reflection_result["decision"]

        print("Reflection Decision:", reflection_decision)

        steps.append({
            "type": "Reflection Decision",
            "content": reflection_decision
        })

        if reflection_decision.get("retry") is not True:

            return {
                "success": False,
                "error": error,
                "reflection": reflection_decision.get("reason"),
                "steps": steps
            }

        corrected_action = reflection_decision.get("action")

        if not isinstance(corrected_action, dict):

            return {
                "success": False,
                "error": "Reflection returned an invalid action",
                "steps": steps
            }

        if corrected_action.get("action") not in ["math_tool", "api_tool"]:

            return {
                "success": False,
                "error": "Reflection suggested an unsupported action",
                "steps": steps
            }

        action = corrected_action

        print("Retrying with corrected action...")

    return {
        "success": False,
        "error": "Agent stopped",
        "steps": steps
    }


# Main Program

if __name__ == "__main__":

    query = input("Enter your question: ")

    result = run_agent(query)

    print("\n--- FINAL ANSWER ---")

    if result["success"]:

        print(result["answer"])

    else:

        print("Error:", result["error"])
