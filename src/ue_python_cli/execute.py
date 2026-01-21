"""Python code execution in Unreal Editor"""

from __future__ import annotations

import sys

from upyrc import upyre

from ue_python_cli.connection import get_connection


def execute_in_unreal(
    code: str,
    filename: str = "<string>",
    timeout: float = 5.0,
    host: str | None = None,
    port: int | None = None,
) -> int:
    """
    Execute Python code in a running Unreal Editor instance.

    Args:
        code: Python code to execute
        filename: Filename for error messages (default: "<string>")
        timeout: Execution timeout in seconds
        host: Optional specific host to connect to
        port: Optional specific port to connect to

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        conn = get_connection(timeout=timeout)
    except Exception as e:
        print(f"Error creating connection: {e}", file=sys.stderr)
        return 1

    try:
        conn.open_connection()
    except upyre.ConnectionError:
        print("Error: Could not connect to Unreal Editor.", file=sys.stderr)
        print("Make sure:", file=sys.stderr)
        print("  - Unreal Editor is running", file=sys.stderr)
        print("  - Python plugin is enabled", file=sys.stderr)
        print("  - 'Enable Remote Execution' is checked in Editor Preferences > Plugins > Python", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error connecting to Unreal Editor: {e}", file=sys.stderr)
        return 1

    try:
        result = conn.execute_python_command(
            code,
            exec_type=upyre.ExecTypes.EXECUTE_FILE,
            timeout=timeout,
            raise_exc=False,
        )

        # Print output
        if result.output:
            for entry in result.output:
                output_type = entry.get("type", "Info")
                output_text = entry.get("output", "")
                if output_type == "Warning":
                    print(f"Warning: {output_text}", file=sys.stderr)
                elif output_type == "Error":
                    print(f"Error: {output_text}", file=sys.stderr)
                else:
                    print(output_text)

        # Print result if available and not None
        if result.success:
            result_value = result.data.get("result", "None")
            if result_value and result_value != "None":
                print(result_value)
            # Print REPL-style prompt to indicate completion
            print(">>>")
            return 0
        else:
            # Print error details
            error_msg = result.result
            if error_msg and error_msg != "None":
                print(f"Execution failed: {error_msg}", file=sys.stderr)
            return 1

    except socket.timeout:
        print(f"Error: Execution timed out after {timeout} seconds.", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error during execution: {e}", file=sys.stderr)
        return 1
    finally:
        try:
            conn.close_connection()
        except Exception:
            pass


# Import socket for timeout exception
import socket
