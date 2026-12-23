"""Desktop (notify-send) and phone (ntfy) notifications.

Phone push is sent only when the topic environment variable is set
(default PLAYBOOK_NTFY_TOPIC). Failures never raise: a missed notification
must not break a run.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request

from .common import load_config, project_root


def send(title: str, message: str, priority: str = "default") -> list[str]:
    """Send to every available channel. Returns the channels that worked."""
    sent = []
    if shutil.which("notify-send"):
        urgency = "critical" if priority == "high" else "normal"
        try:
            subprocess.run(
                ["notify-send", "--app-name=Claude", f"--urgency={urgency}", title, message],
                check=True, timeout=5, capture_output=True,
            )
            sent.append("desktop")
        except (subprocess.SubprocessError, OSError):
            pass
    cfg = load_config(project_root())["notify"]
    topic = os.environ.get(cfg.get("ntfy_topic_env", "PLAYBOOK_NTFY_TOPIC"), "").strip()
    if topic:
        url = cfg.get("ntfy_server", "https://ntfy.sh").rstrip("/") + "/" + topic
        req = urllib.request.Request(
            url, data=message.encode(), method="POST",
            headers={"Title": title.encode("ascii", "ignore").decode(), "Priority": priority, "Tags": "robot"},
        )
        try:
            urllib.request.urlopen(req, timeout=10).close()
            sent.append("phone")
        except OSError:
            pass
    return sent


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="scripts/notify", description="Send a notification.")
    ap.add_argument("title", nargs="?", default="Claude")
    ap.add_argument("message", nargs="?", default="")
    ap.add_argument("--priority", choices=["low", "default", "high"], default="default")
    ap.add_argument("--hook", action="store_true", help="read a Claude Code Notification hook event from stdin")
    args = ap.parse_args(argv)
    title, message = args.title, args.message
    if args.hook:
        try:
            event = json.load(sys.stdin)
        except ValueError:
            event = {}
        title = event.get("title") or f"Claude: {project_root().name}"
        message = event.get("message") or "Claude needs your attention"
    sent = send(title, message or title, args.priority)
    if not args.hook:
        print("sent: " + (", ".join(sent) if sent else "nothing (no notify-send, no ntfy topic set)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
