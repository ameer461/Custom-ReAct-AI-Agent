
import json
import re

from llm import generate_response


MAX_RETRIES = 2


def extract_json(text):

    text = text.strip()

    # Remove Markdown JSON code fences
    text = re.sub(r"```(?:json)?", "", text, flags=re.IGNORECASE)
    text = text.replace("```", "").strip()

    # Extract JSON object
    start = text.find("{")

    if start == -1:
        raise ValueError("JSON not found in response")

    # Find matching closing brace
    depth = 0
    in_string = False
    escape = False

    for index in range(start, len(text)):

        char = text[index]

        if char == '"' and not escape:
            in_string = not in_string

        if not in_string:

            if char == "{":
                depth += 1

            elif char == "}":
                depth -= 1

                if depth == 0:
                    json_text = text[start:index + 1]
                    return json.loads(json_text)

        if char == "\\" and not escape:
            escape = True
        else:
            escape = False

    raise ValueError("Incomplete JSON response")


def reflect_on_error(user_query, failed_action, error):

    prompt = f"""
You are a Reflection Engine for a custom ReAct agent.

The tool execution failed.

User Query:
{user_query}

Failed Action:
{json.dumps(failed_action)}

Error:
{error}

Analyze the error.

Rules:
1. Suggest corrected inputs only if safely possible.
2. Never invent information.
3. Never divide by zero.
4. Do not change the user's intended operation.
5. If correction is not possible, stop retrying.
6. Return ONLY valid JSON.
7. Do not use Markdown code blocks.

If correction is possible:

{{
    "retry": true,
    "action": {{
        "action": "math_tool",
        "operation": "add",
        "a": 10,
        "b": 5
    }},
    "reason": "Explanation of correction"
}}

If correction is not possible:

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

        if not isinstance(decision.get("retry"), bool):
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


if __name__ == "__main__":

    # Intentionally create an invalid math operation
    failed_action = {
        "action": "math_tool",
        "operation": "addition",
        "a": 10,
        "b": 5
    }

    result = reflect_on_error(
        "Add 10 and 5",
        failed_action,
        "Invalid math operation"
    )

    print("\n--- REFLECTION RESULT ---")
    print(result)
