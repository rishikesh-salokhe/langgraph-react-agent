import ast
import math
import operator
import statistics as stats
from langchain.tools import tool


# The expression comes from users, so it is parsed and walked, never passed to eval().
_OPERATORS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
    ast.UAdd: operator.pos, ast.USub: operator.neg,
}
_NAMES = {k: v for k, v in math.__dict__.items() if not k.startswith("_")}
_NAMES.update({"abs": abs, "round": round, "pow": pow})


def _check_size(name, args):
    """Reject inputs that would freeze the server by building enormous numbers."""
    if name == "pow" and len(args) >= 2 and (abs(args[0]) > 1e100 or abs(args[1]) > 1000):
        raise ValueError("number is too large")
    if name in ("factorial", "comb", "perm") and any(abs(a) > 1000 for a in args):
        raise ValueError("number is too large")


def _evaluate(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.Name) and node.id in _NAMES and not callable(_NAMES[node.id]):
        return _NAMES[node.id]
    if isinstance(node, (ast.List, ast.Tuple)):
        return [_evaluate(item) for item in node.elts]
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPERATORS:
        return _OPERATORS[type(node.op)](_evaluate(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
        left, right = _evaluate(node.left), _evaluate(node.right)
        if isinstance(left, list) or isinstance(right, list):
            raise ValueError("lists cannot be used with operators")
        if isinstance(node.op, ast.Pow):
            _check_size("pow", [left, right])
        return _OPERATORS[type(node.op)](left, right)
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and callable(_NAMES.get(node.func.id)) and not node.keywords):
        args = [_evaluate(arg) for arg in node.args]
        _check_size(node.func.id, args)
        return _NAMES[node.func.id](*args)
    raise ValueError("only numbers, math operators and math functions are allowed")


@tool
def calculator(expression: str) -> str:
    """Evaluate a mathematical expression.
    Examples: '25 * 47', 'sqrt(144)', '(100 + 50) / 3', '2 ** 10'
    """
    try:
        if len(expression) > 500:
            return "Error: expression is too long"
        result = _evaluate(ast.parse(expression, mode="eval").body)
        return f"{expression} = {result}"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def statistics_calculator(numbers: str) -> str:
    """Calculate statistics for a comma-separated list of numbers.
    Example: '10, 20, 30, 40, 50'
    Returns: mean, median, mode, std deviation, min, max, sum, count.
    """
    try:
        nums = [float(x.strip()) for x in numbers.split(",")]
        result = {
            "count": len(nums),
            "sum": sum(nums),
            "mean": stats.mean(nums),
            "median": stats.median(nums),
            "min": min(nums),
            "max": max(nums),
            "range": max(nums) - min(nums),
        }
        if len(nums) >= 2:
            result["std_dev"] = round(stats.stdev(nums), 4)
            result["variance"] = round(stats.variance(nums), 4)
        try:
            result["mode"] = stats.mode(nums)
        except stats.StatisticsError:
            result["mode"] = "no unique mode"
        return "\n".join(f"{k}: {v}" for k, v in result.items())
    except Exception as e:
        return f"Statistics error: {str(e)}"


@tool
def percentage_calculator(operation: str, value1: float, value2: float = 0) -> str:
    """Calculate percentages.
    Operations:
    - 'of'       → what is value1% of value2?
    - 'what'     → value1 is what % of value2?
    - 'increase' → % increase from value1 to value2
    - 'decrease' → % decrease from value1 to value2
    - 'add'      → add value1% to value2
    - 'subtract' → subtract value1% from value2
    """
    op = operation.lower()
    if op == "of":
        return f"{value1}% of {value2} = {value1 * value2 / 100}"
    elif op == "what":
        return f"{value1} is {value1 / value2 * 100:.2f}% of {value2}"
    elif op == "increase":
        return f"% increase from {value1} to {value2} = {(value2 - value1) / value1 * 100:.2f}%"
    elif op == "decrease":
        return f"% decrease from {value1} to {value2} = {(value1 - value2) / value1 * 100:.2f}%"
    elif op == "add":
        return f"{value2} + {value1}% = {value2 + (value1 * value2 / 100)}"
    elif op == "subtract":
        return f"{value2} - {value1}% = {value2 - (value1 * value2 / 100)}"
    return "Unknown operation. Use: of, what, increase, decrease, add, subtract"


@tool
def loan_emi_calculator(principal: float, annual_rate: float, months: int) -> str:
    """Calculate loan EMI, total payment, and total interest.
    principal: loan amount
    annual_rate: interest rate in % (e.g. 8.5)
    months: tenure in months (e.g. 60 for 5 years)
    """
    r = annual_rate / 12 / 100
    if r == 0:
        emi = principal / months
    else:
        emi = principal * r * (1 + r) ** months / ((1 + r) ** months - 1)
    total = emi * months
    interest = total - principal
    return (
        f"EMI: ₹{emi:,.2f}/month\n"
        f"Total Payment: ₹{total:,.2f}\n"
        f"Total Interest: ₹{interest:,.2f}\n"
        f"Principal: ₹{principal:,.2f}"
    )