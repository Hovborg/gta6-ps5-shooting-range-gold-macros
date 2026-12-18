"""One visual decision per command. Only the local player or agent reads medals."""
from contextlib import contextmanager, redirect_stdout
from io import StringIO
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from uuid import uuid4

import spil
from baner import ROOT, digest, require
from motor.ai_catalog import challenge, missing
from spil import local


@contextmanager
def exclusive(folder):
    """The OS releases the lock even if the agent exits unexpectedly."""
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "turn.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("An agent turn is in progress.") from exc
        yield


def load(folder):
    path = folder / "progress.json"
    return json.loads(path.read_bytes()) if path.is_file() else {}


def save(folder, state):
    folder.mkdir(parents=True, exist_ok=True)
    temp = folder / (uuid4().hex + ".tmp")
    temp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    replace_file(temp, folder / "progress.json")


def replace_file(temp, target):
    # Windows can briefly lock the previous screen or progress file.
    # Retry only the rename, never the observation or controller action.
    for attempt in range(4):
        try:
            temp.replace(target)
            return
        except PermissionError as exc:
            if attempt == 3 or getattr(exc, "winerror", None) not in (5, 32):
                raise
            time.sleep(.025 * (attempt + 1))


def probe(name, refs, image):
    # Isolate the offline dry run, which temporarily disables the archive writer.
    command = [sys.executable, "-X", "utf8", str(ROOT / "spil.py"), name, "--data",
               str(refs.resolve()), "--billede", str(image.resolve())]
    proc = subprocess.run(command, cwd=ROOT, text=True, encoding="utf-8", errors="replace",
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if proc.returncode:
        raise RuntimeError(proc.stdout[-600:].strip() or f"Launcher exited with {proc.returncode}")
    match = re.search(r"^Første foreslåede input \('([a-z0-9]+)',", proc.stdout, re.MULTILINE)
    resume = name in ("Griffin-Compound-Intermediate", "Griffin-Compound-Master")
    allowed = ("options",) if resume else ("cross", "right", "up", "l1")
    require(match and match[1] in allowed, "Unrecognised start screen.")
    if name == "Zombie-Master":
        require("Første foreslåede input ('right', 0, 1)" in proc.stdout, "Unexpected camera input.")
        return {"id": name, "first_stick": "right", "x": 0, "y": 1, "offline": True}
    if name in ("Saloon-Advanced", "Zombie-Advanced"):
        require("Første foreslåede input ('right', 0.5, 0)" in proc.stdout, "Unexpected camera input.")
        return {"id": name, "first_stick": "right", "x": .5, "y": 0, "offline": True}
    return {"id": name, "first_button": match[1], "offline": True}


def read_frame(pad):
    import cv2
    import numpy as np
    local.guard()
    width, height, rgb = pad.frame()
    require((width, height, len(rgb)) == (1280, 720, 1280*720*3), "Expected a 1280x720 RGB frame.")
    return cv2.cvtColor(np.frombuffer(rgb, np.uint8).reshape(720, 1280, 3), cv2.COLOR_RGB2BGR)


def observe(folder, state, data_key):
    import cv2
    with local.viewer() as pad:
        frame = read_frame(pad)
    image = folder / "screen.png"
    ok, raw = cv2.imencode(".png", frame)
    require(ok, "Cannot encode the game frame.")
    tmp = folder / (uuid4().hex + ".tmp")
    tmp.write_bytes(raw.tobytes())
    replace_file(tmp, image)
    state["view"] = {"token": uuid4().hex, "time": time.time(), "hash": digest(image),
                     "data": data_key}
    save(folder, state)
    return {"image": os.path.relpath(image, ROOT), "token": state["view"]["token"],
            "pending": state.get("pending"), "started": state.get("started")}


def check_view(state, image, token):
    view = state.get("view")
    require(view and token == view["token"] and 0 <= time.time() - view["time"] <= 120
            and image.is_file() and digest(image) == view["hash"], "Get a fresh screen and inspect it.")


def check_still(pad, image):
    import cv2
    import numpy as np
    seen = cv2.imdecode(np.frombuffer(image.read_bytes(), np.uint8), cv2.IMREAD_COLOR)
    current = read_frame(pad)
    require(seen is not None and seen.shape == current.shape, "Screen size changed.")
    # Compare local regions so a highlight moving on a static menu is visible.
    delta = cv2.absdiff(seen, current)
    blocks = delta.reshape(18, 40, 32, 40, 3).mean(axis=(1, 3, 4))
    require(blocks.max() < 36 and blocks.mean() < 10, "Screen changed. Inspect it again.")


def record(args, folder, state):
    require(state.get("pending") == args.id, "No matching attempt awaiting review.")
    target = challenge(args.id)["target"]
    require(args.value >= 0, "Negative value.")
    if args.medal == "gold":
        require(state.get("started"), "No confirmed start for this attempt.")
        value = target["value"]
        meets = args.value <= value if target["operator"] == "<=" else args.value >= value
        require(args.value > 0 and meets, "Result does not meet the gold target.")
        state.setdefault("gold", {})[args.id] = {"value": args.value, "unit": target["unit"],
                                                "screen_sha256": state["view"]["hash"]}
    attempts = state.setdefault("attempts", {})
    count = attempts.get(args.id, {}).get("count", 0)
    attempts[args.id] = {"count": count + 1, "medal": args.medal, "value": args.value}
    state.pop("pending")
    state.pop("started", None)
    state.pop("view")
    save(folder, state)
    return {"id": args.id, "reported_medal": args.medal, "value": args.value, "unit": target["unit"]}


def step(args, folder):
    state = load(folder)
    image = folder / "screen.png"
    if args.action != "screen":
        check_view(state, image, args.seen)
    if args.action == "record":
        return record(args, folder, state)
    data_key = hashlib.sha256(os.fsencode(os.path.normcase(args.data.resolve()))).hexdigest()
    if args.action != "screen":
        require(state["view"]["data"] == data_key, "Use the same reference folder as the last screen.")
    local.configure(args.data, args.live)
    local.guard()
    if args.action == "screen":
        return observe(folder, state, data_key)
    if args.action == "run":
        require(not state.get("pending"), "Review the previous attempt first.")
        require(args.id not in state.get("gold", {}), "Gold already reported.")
        require(not missing(args.id, args.data), "Local references missing. Use data to list them.")
        probe(args.id, args.data, image)
    with local.viewer() as pad:
        check_view(state, image, args.seen)
        check_still(pad, image)
        state.pop("view")
        if args.action == "run":
            state["pending"] = args.id
            state["started"] = False
        # Consume the decision before sending anything. A failed command is never retried blindly.
        save(folder, state)
        if args.action == "menu":
            pad.menu(args.key)
    if args.action == "run":
        local.guard()
        # Keep live execution in the foreground so Ctrl+C unwinds the controller context.
        with redirect_stdout(StringIO()):
            state["started"] = spil.main([args.id, "--data", str(args.data), "--live", str(args.live)])
        save(folder, state)
    time.sleep(.5)
    return observe(folder, state, data_key)
