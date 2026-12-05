
import json
from llm import generate_response


MAX_RETRIES = 2


def extract_json(text):

    text = text.strip()

    # Remove Markdown code blocks if Gemini returns them
    if text.startswith("```"):
        text = text.replace("```json", "")
        text = text.replace("```", "")

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("JSON not found in response")

    return json.loads(text[start:end + 1])


def reflect_on_error(user_query, failed_action, error):

    prompt = f"""
You are a Reflection Engine for a custom ReAct agent.

The tool execution failed.

User Query: {user_query}

Failed Action:
{json.dumps(failed_action)}

Error:
{error}

Analyze the error.

Suggest corrected inputs only if the error can be safely fixed.

Rules:
1. Never invent information that the user did not provide.
2. Never divide by zero.
3. Do not change the user's intended mathematical operation.
4. If the error cannot be safely fixed, stop retrying.
5. Return ONLY valid JSON.
6. Do not use Markdown code blocks.

If correction is possible, return:

{{
    "retry": true,
    "action": {{
        "action": "math_tool",
        "operation": "multiply",
        "a": 10,
        "b": 5
    }},
    "reason": "Explanation of correction"
}}

If correction is not possible, return:

{{
    "retry": false,
    "reason": "Why retry is not possible"
}}
"""

    response = generate_response(prompt)

    if not response["success"]:
        return {
            "success": False,
            "error": response["error"]
        }

    try:

        decision = extract_json(response["response"])

        if not isinstance(decision, dict):
            raise ValueError("Invalid reflection response")

        if decision.get("retry") not in [True, False]:
            raise ValueError("Missing or invalid retry decision")

        return {
            "success": True,
            "decision": decision
        }

    except (json.JSONDecodeError, ValueError) as e:

        return {
            "success": False,
            "error": str(e)
        }


# Testing Reflection Engine

if __name__ == "__main__":

    failed_action = {
        "action": "math_tool",
        "operation": "divide",
        "a": 10,
        "b": 0
    }

    result = reflect_on_error(
        "What is 10 divided by 0?",
        failed_action,
        "Cannot divide by zero"
    )

    print("\n--- REFLECTION RESULT ---")
    print(result)
