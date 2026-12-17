import json
import logging
from dataclasses import dataclass
from typing import Literal

from openai import OpenAI

from config import OPENAI_API_KEY, OPENAI_MODEL
from tools.calculator import calculate
from tools.research import search_research


logger = logging.getLogger(__name__)

OPENAI_BASE_URL = "https://openai.generative.engine.capgemini.com/v1"

MAX_TOOL_CALLS = 12
MAX_TOOL_ARGUMENT_LENGTH = 2048
MAX_ITERATIONS = 5


SYSTEM_INSTRUCTIONS = (
    "You are a research assistant. "
    "Use the calculator for arithmetic and search_research "
    "for findings in the local research dataset. "
    "The research tool is not live internet research. "
    "Do not invent sources or citations."
)


class AgentExecutionError(Exception):
    pass


@dataclass(frozen=True)
class AgentResult:
    answer: str
    status: Literal[
        "completed",
        "iteration_limit",
        "tool_call_limit"
    ]
    iterations: int
    tool_calls: int
    provider: str


# Initialize OpenAI client
def create_client():

    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is missing.")

    if not OPENAI_MODEL:
        raise ValueError("OPENAI_MODEL is missing.")

    return OpenAI(
        api_key=OPENAI_API_KEY,
        base_url=OPENAI_BASE_URL
    )


# Define tools directly
def get_openai_tools():

    return [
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
                    "required": ["expression"],
                    "additionalProperties": False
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
                    "required": ["query"],
                    "additionalProperties": False
                }
            }
        }
    ]


# Validate and execute tools
def execute_tool(name, raw_arguments):

    try:
        if isinstance(raw_arguments, str):

            if len(raw_arguments) > MAX_TOOL_ARGUMENT_LENGTH:
                raise ValueError("Tool arguments are too long.")

            arguments = json.loads(raw_arguments)

        else:
            arguments = raw_arguments

        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a JSON object.")

        if name == "calculate":

            if set(arguments) != {"expression"}:
                raise ValueError("Invalid calculator arguments.")

            expression = arguments["expression"]

            if not isinstance(expression, str) or not expression.strip():
                raise ValueError("Expression must be a non-empty string.")

            return calculate(expression)

        if name == "search_research":

            if set(arguments) != {"query"}:
                raise ValueError("Invalid research arguments.")

            query = arguments["query"]

            if not isinstance(query, str) or not query.strip():
                raise ValueError("Query must be a non-empty string.")

            if len(query) > 500:
                raise ValueError("Query cannot exceed 500 characters.")

            return search_research(query)

        raise ValueError(f"Unknown tool: {name}")

    except (ValueError, TypeError, KeyError) as exc:

        logger.warning("Tool failed: %s", exc)

        return {"error": str(exc)}

    except OSError:

        logger.warning("Local research data could not be read.")

        return {
            "error": "The local research data could not be read."
        }


# Run OpenAI agent
def run_agent(
    goal: str,
    *,
    max_iterations: int = MAX_ITERATIONS,
    max_tool_calls: int = MAX_TOOL_CALLS
) -> AgentResult:

    if not isinstance(goal, str) or not goal.strip():
        raise ValueError("Provide a non-empty research goal.")

    if not 1 <= max_iterations <= 100:
        raise ValueError("max_iterations must be between 1 and 100.")

    if max_tool_calls < 1:
        raise ValueError("max_tool_calls must be at least one.")

    client = create_client()
    tools = get_openai_tools()

    messages = [
        {
            "role": "system",
            "content": SYSTEM_INSTRUCTIONS
        },
        {
            "role": "user",
            "content": goal.strip()
        }
    ]

    seen_calls = set()
    calls_handled = 0

    for iteration in range(1, max_iterations + 1):

        print("\n" + "=" * 50)
        print(f"ITERATION {iteration} / {max_iterations}")
        print("=" * 50)

        print("STEP 1: Sending question to OpenAI...")

        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0.2
        )

        if isinstance(response, str):
            try:
                response = json.loads(response)
            except json.JSONDecodeError as exc:
                raise AgentExecutionError(
                    "OpenAI returned an unexpected string response."
                ) from exc

        if isinstance(response, dict):

            choices = response.get("choices")

            if not choices:
                raise AgentExecutionError(
                    "OpenAI response contains no choices."
                )

            message = choices[0]["message"]
            content = message.get("content")
            tool_calls = message.get("tool_calls") or []

        else:

            if not getattr(response, "choices", None):
                raise AgentExecutionError(
                    "OpenAI response contains no choices."
                )

            message_object = response.choices[0].message

            message = message_object.model_dump(exclude_none=True)
            content = message_object.content
            tool_calls = message_object.tool_calls or []

        messages.append(message)

        # Final answer
        if not tool_calls:

            answer = (content or "").strip()

            if not answer:
                raise AgentExecutionError(
                    "OpenAI returned no final answer."
                )

            print("\nFINAL ANSWER:")
            print(answer)

            print("\nEXECUTION SUMMARY")
            print(f"Total iterations: {iteration}")
            print(f"Total tool calls: {calls_handled}")
            print("Status: Completed")

            return AgentResult(
                answer=answer,
                status="completed",
                iterations=iteration,
                tool_calls=calls_handled,
                provider="openai"
            )

        # Check iteration limit
        if iteration == max_iterations:

            print("\nMaximum iteration limit reached.")

            return AgentResult(
                answer="Maximum iteration limit reached.",
                status="iteration_limit",
                iterations=iteration,
                tool_calls=calls_handled,
                provider="openai"
            )

        # Check tool-call limit
        if calls_handled + len(tool_calls) > max_tool_calls:

            print("\nMaximum tool-call limit reached.")

            return AgentResult(
                answer="Maximum tool-call limit reached.",
                status="tool_call_limit",
                iterations=iteration,
                tool_calls=calls_handled,
                provider="openai"
            )

        print(f"\nSTEP 2: AI requested {len(tool_calls)} tool(s).")

        for tool_call in tool_calls:

            if isinstance(tool_call, dict):

                tool_id = tool_call["id"]
                tool_name = tool_call["function"]["name"]
                raw_arguments = tool_call["function"]["arguments"]

            else:

                tool_id = tool_call.id
                tool_name = tool_call.function.name
                raw_arguments = tool_call.function.arguments

            print("\nSTEP 3: Executing tool")
            print("Selected tool:", tool_name)
            print("Arguments:", raw_arguments)

            fingerprint = json.dumps(
                {
                    "name": tool_name,
                    "arguments": raw_arguments
                },
                sort_keys=True
            )

            if fingerprint in seen_calls:

                result = {
                    "error": "Repeated tool call suppressed."
                }

            else:

                seen_calls.add(fingerprint)

                result = execute_tool(
                    tool_name,
                    raw_arguments
                )

            calls_handled += 1

            print("Tool result:", result)
            print("Total tool calls:", calls_handled)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_id,
                "content": json.dumps(
                    {"result": result},
                    default=str
                )
            })

        print("\nSTEP 4: Tool results sent back to OpenAI.")

    raise AgentExecutionError(
        "Agent stopped unexpectedly."
    )