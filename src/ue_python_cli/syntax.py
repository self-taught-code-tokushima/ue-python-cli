"""Python syntax checking functionality"""

from __future__ import annotations

import ast


def check_syntax(code: str, filename: str = "<string>") -> tuple[bool, str]:
    """
    Check Python code for syntax errors.

    Args:
        code: Python source code to check
        filename: Filename to use in error messages (default: "<string>")

    Returns:
        Tuple of (success, message)
        - success: True if syntax is valid, False otherwise
        - message: Empty string on success, error message on failure
    """
    try:
        ast.parse(code, filename)
        return True, ""
    except SyntaxError as e:
        return False, format_syntax_error(e, code)
    except ValueError as e:
        # ValueError can occur for invalid string literals in some cases
        return False, f"ValueError: {e}"


def format_syntax_error(error: SyntaxError, code: str) -> str:
    """
    Format a SyntaxError into a user-friendly message.

    Args:
        error: The SyntaxError exception
        code: The original source code

    Returns:
        Formatted error message
    """
    lines = code.splitlines()
    parts = []

    # Add error location
    if error.lineno is not None:
        parts.append(f"Syntax error at line {error.lineno}")
        if error.offset is not None:
            parts.append(f", column {error.offset}")
        parts.append(": ")
    else:
        parts.append("Syntax error: ")

    # Add error message
    if error.msg:
        parts.append(error.msg)

    result = "".join(parts)

    # Add the offending line if available
    if error.lineno is not None and 0 < error.lineno <= len(lines):
        line = lines[error.lineno - 1]
        result += f"\n  {line}"

        # Add caret pointing to the error location
        if error.offset is not None and error.offset > 0:
            # offset is 1-indexed
            caret_pos = error.offset - 1
            result += f"\n  {' ' * caret_pos}^"

    return result
