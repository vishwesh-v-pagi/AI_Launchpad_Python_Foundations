import argparse
import json
import logging

from openai import OpenAI

from config import OPENAI_API_KEY, OPENAI_MODEL
from tools.calculator import calculate
from tools.research import search_research


# OpenAI configuration
OPENAI_BASE_URL = "https://openai.generative.engine.capgemini.com/v1"

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(name)s: %(message)s"
)

logger = logging.getLogger(__name__)


# Available tools
agent_tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Perform basic arithmetic calculations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Mathematical expression to calculate."
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_research",
            "description": "Search the local research knowledge base.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Research keywords."
                    }
                },
                "required": ["query"]
            }
        }
    }
]


# Execute selected tool
def execute_tool(name, arguments):

    if name == "calculate":
        return calculate(arguments["expression"])

    if name == "search_research":
        return search_research(arguments["query"])

    raise ValueError(f"Unknown tool: {name}")


def run_agent(user_question):


    client = OpenAI(
        api_key=OPENAI_API_KEY,
        base_url="https://openai.generative.engine.capgemini.com/v1"
    )

    # Keep the rest of your existing code here

    messages = [
        {
            "role": "system",
            "content": (
                "You are an AI research assistant. "
                "Use the calculator for arithmetic and "
                "search_research for local research questions."
            )
        },
        {
            "role": "user",
            "content": user_question
        }
    ]

    max_iterations = 5
    total_tool_calls = 0

    for step in range(max_iterations):

        print("\n" + "=" * 50)
        print(f"ITERATION {step + 1} / {max_iterations}")
        print("=" * 50)

        print("STEP 1: Sending question to OpenAI...")

        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            tools=agent_tools,
            tool_choice="auto"
        )

        if isinstance(response, str):
            response = json.loads(response)

        if isinstance(response, dict):
            choices = response.get("choices") or []
            if not choices:
                raise ValueError("API response contains no choices.")

            message = choices[0]["message"]
        else:
            if not getattr(response, "choices", None):
                raise ValueError("API response contains no choices.")

            message = response.choices[0].message.model_dump(
                exclude_none=True
            )

        messages.append(message)

        tool_calls = message.get("tool_calls") or []

        if not tool_calls:

            print("\nSTEP 2: No more tools required.")
            print("Agent completed successfully!")

            print("\nFINAL ANSWER:")
            print(message.get("content") or "No answer generated.")

            print("\nEXECUTION SUMMARY")
            print(f"Total iterations: {step + 1}")
            print(f"Total tool calls: {total_tool_calls}")
            print("Status: Completed")

            return

        print(f"\nSTEP 2: AI requested {len(tool_calls)} tool(s).")

        for tool_call in tool_calls:

            tool_name = tool_call["function"]["name"]
            raw_arguments = tool_call["function"]["arguments"]

            arguments = (
                json.loads(raw_arguments)
                if isinstance(raw_arguments, str)
                else raw_arguments
            )

            print("\nSTEP 3: Executing tool")
            print(f"Tool selected: {tool_name}")
            print(f"Arguments: {arguments}")

            try:
                result = execute_tool(tool_name, arguments)
                print(f"Tool result: {result}")

            except (ValueError, KeyError, TypeError) as exc:
                result = {"error": str(exc)}
                print(f"Tool error: {exc}")

            total_tool_calls += 1

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "content": json.dumps(
                    {"result": result},
                    default=str
                )
            })

        print("\nSTEP 4: Tool results added to conversation.")
        print("Continuing to next iteration...")

    print("\n" + "=" * 50)
    print("AGENT STOPPED")
    print("=" * 50)
    print("Reason: Maximum iteration limit reached.")
    print(f"Total iterations: {max_iterations}")
    print(f"Total tool calls: {total_tool_calls}")
    print("Status: Iteration limit reached")

# Main application
def main():

    parser = argparse.ArgumentParser(
        description="OpenAI Research Assistant"
    )

    parser.add_argument(
        "--status",
        action="store_true",
        help="Display OpenAI configuration."
    )

    parser.add_argument(
        "goal",
        nargs="?",
        help="Research question."
    )

    args = parser.parse_args()

    if args.status:
        print("Provider: openai")
        print(f"OpenAI Model: {OPENAI_MODEL}")
        print(f"API Key configured: {bool(OPENAI_API_KEY)}")
        print(f"API Endpoint: {OPENAI_BASE_URL}")
        return 0

    if not OPENAI_API_KEY:
        logger.error("OPENAI_API_KEY is missing.")
        return 1

    if not OPENAI_MODEL:
        logger.error("OPENAI_MODEL is missing.")
        return 1

    question = args.goal

    if not question:
        question = input("\nAsk your AI Research Assistant: ").strip()

    if not question:
        logger.error("Question cannot be empty.")
        return 1

    try:
        run_agent(question)
    except Exception as exc:
        logger.error("Agent failed: %s", exc)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())