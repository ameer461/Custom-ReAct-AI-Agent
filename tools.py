
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


def math_tool(operation, a, b):

    try:
        if operation == "add":
            result = a + b

        elif operation == "subtract":
            result = a - b

        elif operation == "multiply":
            result = a * b

        elif operation == "divide":
            if b == 0:
                raise ZeroDivisionError("Cannot divide by zero")

            result = a / b

        else:
            return {
                "success": False,
                "error": "Invalid operation"
            }

        return {
            "success": True,
            "result": result
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def api_tool():

    url = "https://api.github.com/repos/python/cpython"

    try:
        request = Request(
            url,
            headers={"User-Agent": "Custom-ReAct-Agent"}
        )

        with urlopen(request, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        return {
            "success": True,
            "data": {
                "name": data["full_name"],
                "description": data["description"],
                "stars": data["stargazers_count"]
            }
        }

    except HTTPError as e:
        return {
            "success": False,
            "error": f"HTTP Error: {e.code}"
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


# Testing Tools

if __name__ == "__main__":

    print(math_tool("add", 20, 10))
    print(math_tool("subtract", 50, 20))
    print(math_tool("multiply", 10, 5))
    print(math_tool("divide", 100, 4))
    print(math_tool("divide", 10, 0))

    print(api_tool())
