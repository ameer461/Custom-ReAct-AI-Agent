
import json

from llm import generate_response
from tools import math_tool, api_tool
from reflection import reflect_on_error, MAX_RETRIES, extract_json


# Maximum number of ReAct steps
MAX_STEPS = 5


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

            raise ValueError(
                "Unknown or unsupported action: " + str(action_type)
            )

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


def generate_final_answer(user_query, steps):

    observation_history = [
        step["content"]
        for step in steps
        if step["type"] == "Observation"
    ]

    prompt = f"""
You are a helpful AI assistant.

User Query:
{user_query}

Tool Observations:
{json.dumps(observation_history, indent=2)}

Instructions:
1. Answer using the actual tool observations.
2. Never invent tool results or numerical values.
3. If multiple tools were used, combine their results.
4. Explain the answer clearly.
5. Return only the final answer in normal text.
"""

    return generate_response(prompt)


def run_agent(user_query):

    steps = []

    print("\n--- REACT AGENT STARTED ---")

    # Iterative ReAct loop
    for step_number in range(1, MAX_STEPS + 1):

        print(f"\n========== STEP {step_number} ==========")

        # Include previous actions and observations
        history = [
            {
                "type": step["type"],
                "content": step["content"]
            }
            for step in steps
            if step["type"] in ["Action", "Observation"]
        ]

        prompt = f"""
You are a ReAct AI agent.

Your job is to solve the user's query using the available tools.

User Query:
{user_query}

Available Tools:

1. math_tool:
   Operations: add, subtract, multiply, divide
   Inputs: operation, a, b

2. api_tool:
   No inputs required.
   Fetches Python GitHub repository information.

Previous Actions and Observations:
{json.dumps(history, indent=2)}

Rules:

1. Think about the user's query and previous observations.
2. If another tool is needed, select one action.
3. You may use multiple tools sequentially.
4. Do not repeat a successful tool call unnecessarily.
5. Use previous observations when deciding the next action.
6. If enough information is available, return a final answer.
7. Do not invent tool results.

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

When finished:
{{
    "action": "final",
    "answer": "Your final answer here"
}}
"""

        print("\n--- THOUGHT ---")

        response = generate_response(prompt)

        if response["success"]:
            print("Gemini Raw Response:", response["response"])

        if not response["success"]:

            return {
                "success": False,
                "error": response["error"],
                "steps": steps
            }

        try:

            decision = extract_json(response["response"])

            if not isinstance(decision, dict):
                raise ValueError("Model decision must be a JSON object")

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

        # Stop when the model returns a final answer
        if decision.get("action") == "final":

            answer = decision.get("answer", "")

            print("\n--- FINAL ANSWER ---")
            print(answer)

            return {
                "success": True,
                "answer": answer,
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

            # Successful tool execution
            if result["success"]:

                print("\n--- OBSERVATION ---")
                print(result)

                steps.append({
                    "type": "Observation",
                    "content": result
                })

                # Observation will be included in the next prompt
                break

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

            action = corrected_action

            print("Retrying with corrected action...")

        else:

            return {
                "success": False,
                "error": "Tool execution failed",
                "steps": steps
            }

    # Maximum ReAct steps reached
    print("\n--- MAXIMUM STEPS REACHED ---")
    print("Generating final answer from available observations...")

    final_response = generate_final_answer(user_query, steps)

    if final_response["success"]:

        print("\n--- FINAL ANSWER ---")
        print(final_response["response"])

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


# Main Program

if __name__ == "__main__":

    query = input("Enter your question: ")

    result = run_agent(query)

    if not result["success"]:

        print("\nError:", result["error"])
