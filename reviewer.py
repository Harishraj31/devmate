import ast
from pathlib import Path

FOLDER = Path(__file__).with_name("sandbox")


def review_code(filename):
    """Check a Python file in the sandbox folder for common problems."""
    name = Path(filename).name
    matches = sorted(FOLDER.rglob(name)) if name.lower().endswith(".py") else []
    if not matches:
        return f"No Python file named {name} in the sandbox folder."
    try:
        tree = ast.parse(matches[0].read_text(encoding="utf-8-sig"))
    except SyntaxError as error:
        return f"Line {error.lineno}: syntax error: {error.msg}"
    issues = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not ast.get_docstring(node):
                issues.append((node.lineno, f"function '{node.name}' has no docstring"))
            if any(isinstance(d, (ast.List, ast.Dict, ast.Set)) for d in node.args.defaults):
                issues.append((node.lineno, f"'{node.name}' uses a mutable default value"))
        elif isinstance(node, ast.ExceptHandler) and node.type is None:
            issues.append((node.lineno, "bare 'except:' hides errors"))
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
              and node.func.id in ("eval", "exec")):
            issues.append((node.lineno, f"'{node.func.id}' can run unsafe code"))
    return "\n".join(f"Line {n}: {text}" for n, text in sorted(issues)) or "No issues found."
