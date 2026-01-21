"""CLI interface for ue-python-cli"""

from __future__ import annotations

import argparse
import sys
import os

from ue_python_cli import __version__
from ue_python_cli.syntax import check_syntax
from ue_python_cli.execute import execute_in_unreal
from ue_python_cli.connection import list_instances


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the CLI."""
    parser = argparse.ArgumentParser(
        prog="ue-python",
        description="CLI tool for executing Python code in Unreal Engine",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # check command
    check_parser = subparsers.add_parser(
        "check",
        help="Check Python code syntax",
        description="Validate Python code syntax without executing it",
    )
    check_parser.add_argument(
        "code",
        help="Python code string or path to a .py file",
    )

    # exec command
    exec_parser = subparsers.add_parser(
        "exec",
        help="Execute Python code in Unreal Editor",
        description="Execute Python code in a running Unreal Editor instance",
    )
    exec_parser.add_argument(
        "code",
        help="Python code string or path to a .py file",
    )
    exec_parser.add_argument(
        "--timeout",
        type=float,
        default=5.0,
        help="Connection timeout in seconds (default: 5.0)",
    )
    exec_parser.add_argument(
        "--host",
        type=str,
        default=None,
        help="Specific host to connect to (format: host:port)",
    )

    # list command
    list_parser = subparsers.add_parser(
        "list",
        help="List available Unreal Editor instances",
        description="Discover and list all running Unreal Editor instances with Remote Execution enabled",
    )
    list_parser.add_argument(
        "--timeout",
        type=float,
        default=1.0,
        help="Discovery timeout in seconds (default: 1.0)",
    )

    return parser


def resolve_code(code_arg: str) -> tuple[str, str]:
    """
    Resolve the code argument to actual code content.

    Args:
        code_arg: Either a Python code string or a path to a .py file

    Returns:
        Tuple of (code_content, filename)

    Raises:
        FileNotFoundError: If the argument looks like a file path but doesn't exist
    """
    # Check if it looks like a file path
    if code_arg.endswith(".py") or os.path.exists(code_arg):
        if os.path.isfile(code_arg):
            with open(code_arg, "r", encoding="utf-8") as f:
                return f.read(), os.path.abspath(code_arg)
        elif code_arg.endswith(".py"):
            raise FileNotFoundError(f"File not found: {code_arg}")

    return code_arg, "<string>"


def cmd_check(args: argparse.Namespace) -> int:
    """Handle the 'check' command."""
    try:
        code, filename = resolve_code(args.code)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    success, message = check_syntax(code, filename)
    if success:
        print("Syntax OK")
        return 0
    else:
        print(message, file=sys.stderr)
        return 1


def cmd_exec(args: argparse.Namespace) -> int:
    """Handle the 'exec' command."""
    try:
        code, filename = resolve_code(args.code)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    # First check syntax
    success, message = check_syntax(code, filename)
    if not success:
        print(message, file=sys.stderr)
        return 1

    # Parse host:port if provided
    host = None
    port = None
    if args.host:
        try:
            host, port_str = args.host.rsplit(":", 1)
            port = int(port_str)
        except ValueError:
            print(f"Error: Invalid host format '{args.host}'. Expected format: host:port", file=sys.stderr)
            return 1

    return execute_in_unreal(code, filename, timeout=args.timeout, host=host, port=port)


def cmd_list(args: argparse.Namespace) -> int:
    """Handle the 'list' command."""
    return list_instances(timeout=args.timeout)


def main() -> int:
    """Main entry point for the CLI."""
    parser = create_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "check":
        return cmd_check(args)
    elif args.command == "exec":
        return cmd_exec(args)
    elif args.command == "list":
        return cmd_list(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
