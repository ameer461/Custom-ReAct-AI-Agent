
import os
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


def load_api_key():

    # First check environment variable (Vercel)
    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key:
        return api_key

    # Fallback to local .env file
    env_path = Path(__file__).parent / ".env"

    if not env_path.exists():
        raise FileNotFoundError("GEMINI_API_KEY not configured")

    for line in env_path.read_text(encoding="utf-8").splitlines():

        if line.startswith("GEMINI_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")

    raise ValueError("GEMINI_API_KEY not found in .env")


def generate_response(prompt):

    try:
        api_key = load_api_key()

        url = (
            "https://generativelanguage.googleapis.com/v1beta/"
            "models/gemini-3.5-flash-lite:generateContent"
        )

        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0.1,
                "maxOutputTokens": 512
            }
        }

        request = Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key
            },
            method="POST"
        )

        with urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))

        answer = "".join(
            part.get("text", "")
            for part in data["candidates"][0]["content"]["parts"]
        )

        return {
            "success": True,
            "response": answer
        }

    except HTTPError as e:
        error_details = e.read().decode("utf-8")
        return {
            "success": False,
            "error": f"HTTP Error {e.code}: {error_details}"
        }

    except URLError as e:
        return {
            "success": False,
            "error": f"Network Error: {e.reason}"
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# Testing Gemini

if __name__ == "__main__":

    result = generate_response(
        'Return only this JSON: {"action": "final", "answer": "Hello"}'
    )

    print(result)
