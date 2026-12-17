def calculate(expression: str):
    """
    Safely evaluate basic arithmetic expressions.
    Supports addition, subtraction, multiplication,
    division and parentheses.
    """

    allowed = set("0123456789+-*/(). ")

    if not expression or not set(expression).issubset(allowed):
        raise ValueError("Invalid mathematical expression.")

    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return {
            "expression": expression,
            "result": result
        }
    except ZeroDivisionError:
        raise ValueError("Cannot divide by zero.")
    except Exception:
        raise ValueError("Unable to calculate the expression.")
