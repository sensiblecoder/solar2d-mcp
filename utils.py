"""
Shared utilities for Solar2D MCP Server.
"""

from pathlib import Path

# Track running Corona processes and their log files
running_projects = {}  # {project_path: {"pid": int, "log_file": str, "process": subprocess.Popen}}


def find_main_lua(project_path: str) -> str:
    """Find main.lua in the given project path."""
    path = Path(project_path)

    # If the path is already main.lua
    if path.name == "main.lua" and path.exists():
        return str(path.absolute())

    # If the path is a directory, look for main.lua inside
    if path.is_dir():
        main_lua = path / "main.lua"
        if main_lua.exists():
            return str(main_lua.absolute())

    # If neither works, return the original path (will error later)
    return str(Path(project_path).absolute())


def kill_project_simulators(main_lua_path: str) -> list[int]:
    """SIGTERM every Corona Simulator running this project's main.lua.

    Simulators running other projects are left alone, so several sessions
    (each with its own MCP server) can each keep a simulator open. Their
    log/screenshot/touch/state files are keyed by project name, so two
    different projects never share them. Returns the pids signalled.
    """
    import os
    import signal
    import subprocess

    target = os.path.realpath(main_lua_path)
    try:
        out = subprocess.run(["ps", "-axo", "pid=,command="],
                             capture_output=True, text=True, timeout=5).stdout
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return []

    killed = []
    for line in out.splitlines():
        pid_str, _, command = line.strip().partition(" ")
        if "Corona Simulator" not in command or " -project " not in command:
            continue
        project_arg = command.split(" -project ", 1)[1].strip()
        if os.path.realpath(project_arg) != target:
            continue
        try:
            pid = int(pid_str)
            os.kill(pid, signal.SIGTERM)
            killed.append(pid)
        except (ValueError, ProcessLookupError, PermissionError):
            pass
    return killed
