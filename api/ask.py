
import json
from http.server import BaseHTTPRequestHandler

from agent import run_agent


class handler(BaseHTTPRequestHandler):

    def do_POST(self):

        if self.path != "/api/ask":
            self.send_json({"error": "Endpoint not found"}, 404)
            return

        try:

            content_length = int(self.headers.get("Content-Length", 0))

            if content_length <= 0 or content_length > 1_000_000:
                self.send_json({
                    "error": "Invalid request size"
                }, 400)
                return

            body = self.rfile.read(content_length)

            request_data = json.loads(body.decode("utf-8"))

            question = request_data.get("question", "")

            if not isinstance(question, str) or not question.strip():
                self.send_json({
                    "error": "Please enter a valid question"
                }, 400)
                return

            result = run_agent(question.strip())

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

            self.send_json({
                "error": str(e)
            }, 500)

    def do_GET(self):

        self.send_json({
            "message": "Custom ReAct Agent API is running"
        })

    def send_json(self, data, status=200):

        response = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()

        self.wfile.write(response)
