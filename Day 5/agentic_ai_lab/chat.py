import logging
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from agent import run_agent, AgentExecutionError
from config import OPENAI_API_KEY, OPENAI_MODEL

logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s %(name)s: %(message)s"
)

MAX_HISTORY = 10
STATIC_DIR = Path(__file__).resolve().parent / "static"
HOST = "127.0.0.1"
PORT = 8000


# Build conversation context
def build_context(history, current_message):

    conversation = []

    for item in history[-MAX_HISTORY:]:

        conversation.append(
            f"{item['role'].upper()}: {item['content']}"
        )

    conversation.append(
        f"USER: {current_message}"
    )

    return """
You are a helpful conversational AI assistant.

Use previous conversation history to understand follow-up questions.

Use available tools when necessary.

Do not invent information.

If previous context is insufficient, ask the user to clarify.

CONVERSATION HISTORY:
""" + "\n".join(conversation)


# Start chatbot
def start_chat():

    if not OPENAI_API_KEY:
        raise ValueError(
            "OPENAI_API_KEY is missing. Check your .env file."
        )

    if not OPENAI_MODEL:
        raise ValueError(
            "OPENAI_MODEL is missing. Check your .env file."
        )

    history = []

    print("\n===================================")
    print("       AI RESEARCH CHATBOT")
    print("===================================")

    print("Provider: OpenAI")
    print(f"Model: {OPENAI_MODEL}")

    print("\nAsk questions, calculate or research.")
    print("Commands: /clear to reset | /exit to quit")
    print("-----------------------------------")

    while True:

        user_message = input("\nYou: ").strip()

        if not user_message:
            continue

        # Exit chatbot
        if user_message.lower() == "/exit":

            print("\nChat session ended. Goodbye!")
            break

        # Clear conversation memory
        if user_message.lower() == "/clear":

            history.clear()

            print("\nConversation memory cleared.")
            continue

        # Build prompt with previous messages
        prompt = build_context(
            history,
            user_message
        )

        try:

            # Run OpenAI agent
            result = run_agent(prompt)

            if result.status != "completed":

                print(
                    "\nAssistant: I couldn't complete that request."
                )

                print(f"Status: {result.status}")
                continue

            answer = result.answer

            print(f"\nAssistant: {answer}")

            # Store conversation
            history.append({
                "role": "user",
                "content": user_message
            })

            history.append({
                "role": "assistant",
                "content": answer
            })

            # Keep only recent conversation
            history = history[-MAX_HISTORY:]

            print("\n" + "-" * 40)
            print("CHAT SUMMARY")
            print(f"Memory: {len(history) // 2} conversation exchanges")
            print(f"Iterations: {result.iterations}")
            print(f"Tool calls: {result.tool_calls}")
            print(f"Status: {result.status}")
            print("-" * 40)

        except (
            AgentExecutionError,
            ValueError,
            Exception
        ) as error:

            print(
                f"\nAssistant: I encountered an error: {error}"
            )


class ChatRequestHandler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        logging.getLogger(__name__).info(format, *args)

    def send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path

        if path in ("", "/"):
            path = "/index.html"

        if path != "/index.html":
            self.send_error(404)
            return

        file_path = STATIC_DIR / "index.html"

        try:
            body = file_path.read_bytes()
        except OSError:
            self.send_error(404)
            return

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        path = urlparse(self.path).path

        if path != "/chat":
            self.send_error(404)
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(content_length).decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
            self.send_json(400, {"error": "Invalid JSON request."})
            return

        message = body.get("message")
        history = body.get("history", [])

        if not isinstance(message, str) or not message.strip():
            self.send_json(400, {"error": "Message must be non-empty text."})
            return

        if not isinstance(history, list):
            self.send_json(400, {"error": "History must be a JSON list."})
            return

        try:
            prompt = build_context(history[-MAX_HISTORY:], message.strip())
            result = run_agent(prompt)

            if result.status != "completed":
                self.send_json(200, {
                    "answer": "I couldn't complete that request.",
                    "status": result.status
                })
                return

            self.send_json(200, {
                "answer": result.answer,
                "status": result.status
            })
        except (AgentExecutionError, ValueError, Exception) as error:
            logging.getLogger(__name__).exception("Chat request failed")
            self.send_json(500, {
                "error": str(error),
                "answer": "I encountered an error while processing your request."
            })


def start_web_server():
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is missing. Check your .env file.")

    if not OPENAI_MODEL:
        raise ValueError("OPENAI_MODEL is missing. Check your .env file.")

    server = ThreadingHTTPServer((HOST, PORT), ChatRequestHandler)
    print(f"AI Research Assistant running at http://{HOST}:{PORT}")
    server.serve_forever()


if __name__ == "__main__":

    try:
        start_web_server()

    except KeyboardInterrupt:
        print("\n\nChat session ended. Goodbye!")

    except EOFError:
        print("\n\nInput closed. Goodbye!")

    except (AgentExecutionError, ValueError) as error:
        print(f"\nStartup error: {error}")