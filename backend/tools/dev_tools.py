import os
import math
import json
import base64
import hashlib
import re
from langchain.tools import tool


@tool
def python_code_executor(code: str) -> str:
    """Execute a Python code snippet and return printed output.
    Good for: data processing, calculations, string manipulation, list ops.
    Note: No file system access, no external imports allowed.
    """
    # exec() cannot be sandboxed reliably, so it is off unless explicitly enabled.
    # Never enable this on a server that other people can reach.
    if os.getenv("ENABLE_PYTHON_TOOL", "").lower() != "true":
        return "Error: Python execution is disabled on this server."

    import io
    import contextlib

    allowed_builtins = {
        "print": print, "len": len, "range": range, "enumerate": enumerate,
        "zip": zip, "map": map, "filter": filter, "sorted": sorted,
        "list": list, "dict": dict, "set": set, "tuple": tuple,
        "int": int, "float": float, "str": str, "bool": bool,
        "sum": sum, "min": min, "max": max, "abs": abs, "round": round,
        "isinstance": isinstance, "type": type, "repr": repr,
    }
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            exec(code, {"__builtins__": allowed_builtins, "math": math, "json": json})
        result = output.getvalue()
        return result if result else "Code executed successfully (no output)"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def json_formatter(json_string: str) -> str:
    """Format, validate, and pretty-print a JSON string.
    Returns formatted JSON or an error describing what's wrong.
    """
    try:
        parsed = json.loads(json_string)
        formatted = json.dumps(parsed, indent=2, ensure_ascii=False)
        if isinstance(parsed, dict):
            info = f"{len(parsed)} keys"
        elif isinstance(parsed, list):
            info = f"{len(parsed)} items"
        else:
            info = type(parsed).__name__
        return f"Valid JSON ({info}):\n{formatted}"
    except json.JSONDecodeError as e:
        return f"Invalid JSON: {str(e)}"


@tool
def base64_tool(text: str, operation: str = "encode") -> str:
    """Encode or decode text using Base64.
    operation: 'encode' (text → base64) or 'decode' (base64 → text)
    """
    try:
        if operation.lower() == "encode":
            result = base64.b64encode(text.encode()).decode()
            return f"Base64 encoded:\n{result}"
        else:
            result = base64.b64decode(text.encode()).decode()
            return f"Decoded:\n{result}"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def hash_generator(text: str, algorithm: str = "sha256") -> str:
    """Generate a cryptographic hash of the given text.
    Algorithms: md5, sha1, sha256, sha512
    """
    algos = {
        "md5": hashlib.md5,
        "sha1": hashlib.sha1,
        "sha256": hashlib.sha256,
        "sha512": hashlib.sha512,
    }
    algo = algorithm.lower()
    if algo not in algos:
        return f"Unknown algorithm. Choose from: {', '.join(algos.keys())}"
    result = algos[algo](text.encode()).hexdigest()
    return f"{algorithm.upper()}:\n{result}"


@tool
def regex_tester(pattern: str, text: str) -> str:
    """Test a regular expression pattern against text and show all matches.
    Example: pattern='\\d+', text='I have 3 cats and 12 dogs'
    """
    try:
        matches = re.findall(pattern, text)
        if not matches:
            return f"Pattern '{pattern}' found no matches."
        lines = [f"Pattern '{pattern}' found {len(matches)} match(es):"]
        lines += [f"  [{i+1}] {m!r}" for i, m in enumerate(matches)]
        return "\n".join(lines)
    except re.error as e:
        return f"Invalid regex pattern: {str(e)}"