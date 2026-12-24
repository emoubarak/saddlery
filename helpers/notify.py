"""Optional notification through the owner's command. Copied into a tool from saddlery helpers/notify.py."""

import json
import subprocess


def notify(command: list[str] | None, tool: str, title: str, body: str = "", url: str = "",
           level: str = "info") -> bool:
    """Run `notify_command` with the message as JSON on stdin. No command, no notification. Never raises."""
    if not command:
        return False
    message = json.dumps({"tool": tool, "title": title, "body": body, "url": url, "level": level})
    try:
        return subprocess.run(command, input=message, text=True, capture_output=True, timeout=30).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False
