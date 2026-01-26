# ue-python-cli

CLI tool for executing Python code in Unreal Engine.

## Installation

```bash
# direct execution
uvx --from git+https://github.com/self-taught-code-tokushima/ue-python-cli ue-python %command_name%

# install as uv tool
uv tool install git+https://github.com/self-taught-code-tokushima/ue-python-cli
```

## Requirements

- Unreal Editor with Python plugin enabled
- "Enable Remote Execution" checked in Editor Preferences > Plugins > Python

## Usage

### Check Python syntax

```bash
# Check a code string
ue-python check "print('hello')"

# Check a file
ue-python check my_script.py
```

### Execute Python in Unreal Editor

```bash
# Execute code string
ue-python exec "print('Hello from Unreal!')"

# Execute a file
ue-python exec my_script.py

# With timeout
ue-python exec --timeout 10 "import time; time.sleep(5); print('done')"
```

### List available Unreal instances

```bash
ue-python list
```

## License

MIT
