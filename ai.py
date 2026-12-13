"""JSON interface for a local AI agent working through GTA VI Story Mode challenges."""
import argparse
import json
from pathlib import Path
import re
import sys

from baner import INDEX, ROOT
from motor import ai_catalog
from spil import local

HERE = ROOT / "lokalt" / "ai"


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("export", "plan", "data", "probe", "screen", "menu", "run", "record"):
        sub = actions.add_parser(action, allow_abbrev=False)
        if action in ("data", "probe", "run", "record"):
            sub.add_argument("id", choices=INDEX)
        if action == "probe":
            sub.add_argument("image", type=Path)
        if action == "menu":
            sub.add_argument("key", choices=local.MENU_KEYS)
        if action == "record":
            sub.add_argument("medal", choices=("gold", "silver", "bronze", "none", "unknown"))
            sub.add_argument("value", type=int, help="points or integer milliseconds, 0 if unknown")
        if action in ("menu", "run", "record"):
            sub.add_argument("--seen", required=True, help="token of the last screen you inspected")
        if action in ("screen", "menu", "run"):
            sub.add_argument("--live", required=True, type=Path, help="path to PsConnector's psconnector.py")
        if action not in ("export", "record"):
            sub.add_argument("--data", type=Path, default=ROOT / "lokalt" / "work")
    return parser.parse_args(argv)


def execute(argv):
    args = arguments(argv)
    if args.action == "export":
        return ai_catalog.export()
    if args.action == "data":
        return ai_catalog.data(args.id, args.data)
    from motor import ai_session
    if args.action == "plan":
        return ai_catalog.plan(args.data, ai_session.load(HERE))
    if args.action == "probe":
        return ai_session.probe(args.id, args.data, args.image)
    with ai_session.exclusive(HERE):
        return ai_session.step(args, HERE)


if __name__ == "__main__":
    try:
        payload = json.dumps(execute(sys.argv[1:]), ensure_ascii=True, indent=2)
        if sys.argv[1:2] == ["export"]:
            # Keep each nested observation on one line for agents reading a slice of the file.
            payload = re.sub(r"\n(?: {12,}| {10}(?=\]))", "", payload)
        print(payload)
    except KeyboardInterrupt:
        print(json.dumps({"error": "Stopped. Check the game before continuing."}))
        sys.exit(130)
    except (OSError, ValueError, RuntimeError, ImportError, KeyError) as error:
        print(json.dumps({"error": str(error)}))
        sys.exit(1)
