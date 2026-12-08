
import json
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit

from agent import run_agent


BASE_DIR = Path(__file__).parent


class AgentServer(SimpleHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def do_GET(self):

        path = urlsplit(self.path).path

        if path == "/":

            file_path = BASE_DIR / "templates" / "index.html"

            try:
                content = file_path.read_bytes()

                self.send_response(200)
                self.send_header(
                    "Content-Type",
                    "text/html; charset=utf-8"
                )
                self.send_header(
                    "Content-Length",
                    str(len(content))
                )
                self.end_headers()

                self.wfile.write(content)

            except FileNotFoundError:

                self.send_error(404, "index.html not found")

        else:

            super().do_GET()

    def do_POST(self):

        path = urlsplit(self.path).path

        # Support both local and Vercel API routes
        if path not in ["/ask", "/api/ask"]:
            self.send_error(404, "Endpoint not found")
            return

        try:

            content_length = int(
                self.headers.get("Content-Length", 0)
            )

            if content_length <= 0 or content_length > 1_000_000:

                self.send_json({
                    "error": "Invalid request size"
                }, 400)
                return

            body = self.rfile.read(content_length)

            request_data = json.loads(
                body.decode("utf-8")
            )

            question = request_data.get("question", "")

            if not isinstance(question, str) or not question.strip():

                self.send_json({
                    "error": "Please enter a valid question"
                }, 400)
                return

            print("\n--- NEW USER QUESTION ---")
            print(question)

            result = run_agent(question.strip())

            # Display agent execution steps
            print("\n--- AGENT STEPS ---")
            print(
                json.dumps(
                    result.get("steps", []),
                    indent=4
                )
            )

            if result.get("success"):

                self.send_json({
                    "answer": result.get("answer", ""),
                    "steps": result.get("steps", [])
                })

            else:

                self.send_json({
                    "error": result.get("error", "Agent failed"),
                    "reflection": result.get("reflection"),
                    "steps": result.get("steps", [])
                }, 400)

        except json.JSONDecodeError:

            self.send_json({
                "error": "Invalid JSON request"
            }, 400)

        except Exception as e:

            print("SERVER ERROR:", str(e))

            self.send_json({
                "error": str(e)
            }, 500)

    def send_json(self, data, status=200):

        response = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )
        self.send_header(
            "Content-Length",
            str(len(response))
        )
        self.end_headers()

        self.wfile.write(response)


if __name__ == "__main__":

    server = HTTPServer(
        ("127.0.0.1", 8000),
        AgentServer
    )

    print("Custom ReAct Agent Server Started!")
    print("Open http://127.0.0.1:8000 in your browser")

    try:
        server.serve_forever()

    except KeyboardInterrupt:

        print("\nServer stopped.")
        server.server_close()
