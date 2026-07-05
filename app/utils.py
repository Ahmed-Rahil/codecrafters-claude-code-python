import json
import os
import subprocess
from pathlib import Path


DEFAULT_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "Read",
            "description": "Read the contents of a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file to read.",
                    }
                },
                "required": ["file_path"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "Write",
            "description": "Write content to a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file to write.",
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to write into the file.",
                    },
                },
                "required": ["file_path", "content"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "Bash",
            "description": "Execute a shell command",
            "parameters": {
                "type": "object",
                "required": ["command"],
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "The command to execute",
                    }
                },
            },
        },
    },
]


def get_tools() -> list:
    script_path = Path(__file__).resolve().parent
    tools_path = script_path / "tools.json"

    if not tools_path.exists():
        return DEFAULT_TOOLS

    with tools_path.open() as tools_file:
        return json.load(tools_file)


def read_file(file_path: str) -> str:
    with open(file_path) as file:
        return file.read()


def write_file(file_path: str, content: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
    with open(file_path, "w") as file:
        file.write(content)

    return f"Successfully wrote to {file_path}"


def run_bash_command(command: str) -> str:
    result = subprocess.run(
        command,
        shell=True,
        cwd=os.getcwd(),
        capture_output=True,
        text=True,
    )

    output = f"{result.stdout}{result.stderr}".strip()
    if output:
        return output

    if result.returncode == 0:
        return ""

    return f"Command failed with exit code {result.returncode}"