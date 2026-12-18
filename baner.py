"""Læs og kontrollér arkivet uden at importere spilmakroer eller tilgå en PS5."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "arkiv"
SAL = ARCHIVE / "Saloon-Beginner" / "Makroer"
INDEX = json.loads((ROOT / "baner.json").read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def fmt(row, key="resultat"):
    n = row[key]
    if row["enhed"] in ("ms", "ms_tilbage"):
        return f"{n // 1000},{n % 1000:03d} s"
    return f"{n:,} point".replace(",", ".")


def archived(name, rel, suffix):
    file = (ROOT / rel).resolve()
    require(file.is_relative_to(ARCHIVE / name) and file.suffix == suffix and file.is_file(),
            f"Ugyldig fil for {name} • {rel}")
    return file


def events_for(name, row):
    for log in row["log"]:
        data = json.loads(archived(name, log, ".json").read_bytes())
        require(isinstance(data.get("events"), list) and data["events"], f"Tom log • {log}")
        yield from data["events"]


def check_row(name, row):
    require(re.fullmatch(r"[A-Za-z0-9-]+-(Beginner|Intermediate|Advanced|Master)", name), name)
    require(row["enhed"] in ("ms", "point", "ms_tilbage"), name)
    require(row["resultat"] > 0 and row["guld"] > 0, name)
    require(re.fullmatch(r"[a-f0-9]{64}", row["billede_sha256"]), name)
    archived(name, row["kode"], ".py")
    if "koder" in row:
        require(len(row["koder"]) == len(row["log"]) and row["kode"] in row["koder"],
                f"Manglende kodeversion • {name}")
        for code, log in zip(row["koder"], row["log"], strict=True):
            require(archived(name, code, ".py").parent == archived(name, log, ".json").parent,
                    f"Kode og log tilhører forskellige delrunder • {name}")
    events = list(events_for(name, row))
    require(events, f"Manglende log for {name}")
    if row["enhed"] == "ms":
        require(row["resultat"] <= row["guld"], f"For langsom • {name}")
    else:
        require(row["resultat"] >= row["guld"], f"Under guld • {name}")
        if row["enhed"] == "point":
            require(any(e[1] == row["resultat"] for e in events), f"Point mangler • {name}")
    if name in ("Griffin-Loop-Beginner", "Griffin-Loop-Intermediate",
                "Griffin-Loop-Advanced", "Griffin-Hook-Beginner"):
        from motor.loop_data import check_run
        path = archived(name, row["log"][0], ".json")
        log = json.loads(path.read_bytes())
        if name == "Griffin-Hook-Beginner":
            from motor.hook_data import verify
            verify(log, path.parent, row)
        elif name == "Griffin-Loop-Advanced":
            from motor.loop_advanced import verify
            verify(log, path.parent, row)
        elif name == "Griffin-Loop-Intermediate":
            from motor.loop_intermediate import verify
            verify(log, path.parent, row)
        else:
            check_run(log, path.parent, row["resultat"])
    if name == "Saloon-Advanced":
        from motor.saloon_advanced import verify
        verify(row, json.loads(archived(name, row["log"][0], ".json").read_bytes()))
    if name == "Zombie-Advanced":
        from motor.zombie_advanced import verify
        verify(row, json.loads(archived(name, row["log"][0], ".json").read_bytes()))
    if name == "Zombie-Master":
        from motor.zombie_master import verify
        verify(row, json.loads(archived(name, row["log"][0], ".json").read_bytes()))
    if name == "Griffin-Maze-Intermediate":
        from motor.maze_intermediate import verify
        verify(row, json.loads(archived(name, row["log"][0], ".json").read_bytes()))
    if name == "Griffin-Maze-Advanced":
        from motor.maze_advanced import verify
        verify(row, json.loads(archived(name, row["log"][0], ".json").read_bytes()))
    if name == "Griffin-Maze-Master":
        from motor.maze_master import verify
        verify(row, json.loads(archived(name, row["log"][0], ".json").read_bytes()))
    if name == "Griffin-Compound-Intermediate":
        from motor.compound_intermediate import verify
        verify(row, json.loads(archived(name, row["log"][0], ".json").read_bytes()))
    if name == "Griffin-Compound-Advanced":
        from motor.compound_advanced import verify
        verify(row, json.loads(archived(name, row["log"][0], ".json").read_bytes()))
    if name == "Griffin-Compound-Master":
        from motor.compound_master import verify
        verify(row, json.loads(archived(name, row["log"][0], ".json").read_bytes()))
    if name == "Griffin-Villa-Intermediate":
        from motor.villa_intermediate import verify
        verify(row, json.loads(archived(name, row["log"][0], ".json").read_bytes()))
    return len(events)


def saloon_steps():
    record = json.loads((SAL / "Tolv-trin.json").read_bytes())
    require(record["same_round"] is False and len(record["steps"]) == 12, "Saloon • forkert serie")
    for n, step in enumerate(record["steps"], 1):
        path = archived("Saloon-Beginner", (SAL / step["file"]).relative_to(ROOT), ".json")
        require(digest(path) == step["sha256"], step["file"])
        segment = json.loads(path.read_bytes())
        require(step["position"] == segment["position"] == n, "Forkert trin")
        require(step["points"] == [segment["points_before"], segment["points_after"]], "Forkert pointtal")
        yield step, segment


def checksums():
    files = sorted((p for p in ARCHIVE.rglob("*") if p.is_file() and "__pycache__" not in p.parts),
                   key=lambda p: p.as_posix())
    lines = []
    for path in files:
        require(path.resolve().is_relative_to(ARCHIVE) and not path.is_symlink(), str(path))
        require(path.suffix in (".json", ".py"), f"Uventet fil • {path}")
        if path.suffix == ".py":
            compile(path.read_bytes(), str(path), "exec")
        else:
            json.loads(path.read_bytes())
        lines.append(f"{digest(path)}  {path.relative_to(ROOT).as_posix()}\n")
    return "".join(lines)


def check():
    references = json.loads((ROOT / "referencer.json").read_bytes())
    require(set(references) == set(INDEX), "Uoverensstemmelse i referencelisten")
    for name, paths in references.items():
        if name == "Zombie-Master":
            require(paths == sorted("zombie_master/" + file for file in (
                "complete.png", "north.png", "backdrop.npz", "targets.npz",
                "multiplier.npz", "clock.npz", "score.npz",
            )), "Ugyldige Zombie Master-referencer")
            continue
        if name == "Zombie-Advanced":
            require(paths == sorted("zombie_advanced/" + file for file in (
                "complete.png", "north.png", "backdrop.npz", "targets.npz",
                "multiplier.npz", "clock.npz", "score.npz",
            )), "Ugyldige Zombie Advanced-referencer")
            continue
        if name == "Saloon-Advanced":
            require(paths == sorted("saloon_advanced/" + file for file in (
                "complete.png", "north.png", "patroner.npz", "salo_facade.npz",
                "salo_kant.npz", "salo_tal.npz", "spilur.npz",
            )), "Ugyldige Saloon Advanced-referencer")
            continue
        if name == "Griffin-Villa-Intermediate":
            files = ("arrow.png", "complete.jpg", "restart.png", "start.jpg", "north-alt.png", "t9-sun.png",
                     "t9-alt.png", "t11-alt.png", *(f"t{i}.png" for i in range(1, 13)))
            require(paths == [
                "griffin/loop/finish.jpg", "griffin/loop/hud.jpg", "griffin/loop/north.jpg",
            ] + sorted("griffin/villa/" + file for file in files), "Ugyldige Villa-referencer")
            continue
        if name == "Griffin-Compound-Master":
            files = ("baand.png", "ring.png", "sol.png", "map.png", "complete.jpg",
                     *(f"b{i}.png" for i in range(1, 6)), *(f"r{i}.png" for i in range(1, 9)))
            require(paths == sorted("griffin/compound-master/" + file for file in files) + [
                "griffin/loop/advanced-arrow.png", "griffin/loop/finish.jpg",
                "griffin/loop/hud.jpg", "griffin/loop/north.jpg",
            ], "Ugyldige Compound Master-referencer")
            continue
        if name == "Griffin-Compound-Advanced":
            require(paths == [
                "griffin/compound-advanced/complete.jpg", "griffin/compound-advanced/restart.png",
                "griffin/compound-advanced/targets.png", "griffin/loop/advanced-arrow.png",
                "griffin/loop/finish.jpg", "griffin/loop/hud.jpg", "griffin/loop/north.jpg",
            ], "Ugyldige Compound Advanced-referencer")
            continue
        if name == "Griffin-Compound-Intermediate":
            require(paths == [
                "griffin/compound-intermediate/complete.jpg", "griffin/compound-intermediate/finish.jpg",
                "griffin/compound-intermediate/map.png", "griffin/compound-intermediate/stairs.png",
                "griffin/compound-intermediate/targets.png", "griffin/loop/advanced-arrow.png",
                "griffin/loop/finish.jpg", "griffin/loop/hud.jpg", "griffin/loop/north.jpg",
            ], "Ugyldige Compound-referencer")
            continue
        if name in ("Griffin-Maze-Intermediate", "Griffin-Maze-Advanced", "Griffin-Maze-Master"):
            group = "maze" if name.endswith("-Intermediate") else name.removeprefix("Griffin-").lower()
            require(paths == [
                "griffin/loop/advanced-arrow.png", "griffin/loop/finish.jpg",
                "griffin/loop/hud.jpg", "griffin/loop/north.jpg",
                f"griffin/{group}/complete.jpg", f"griffin/{group}/restart.png",
            ], "Ugyldige Maze-referencer")
            continue
        if name == "Griffin-Hook-Beginner":
            require(len(paths) == 7 and set(paths) == {
                "griffin/hook/complete.jpg", "griffin/hook/l1.png", "griffin/hook/restart.png",
                "griffin/loop/advanced-arrow.png", "griffin/loop/finish.jpg",
                "griffin/loop/hud.jpg", "griffin/loop/north.jpg",
            }, "Ugyldige Hook-referencer")
            continue
        if name in ("Griffin-Loop-Beginner", "Griffin-Loop-Intermediate", "Griffin-Loop-Advanced"):
            require(paths and all(re.fullmatch(r"griffin/loop/[a-z0-9-]+\.(?:png|jpg)", p)
                                  for p in paths), "Ugyldig Loop-reference")
            continue
        require(paths and all(re.fullmatch(r"(?:timing_live|ranch|fruitclock)/(?:[\w-]+/)?[\w-]+\.(?:png|jpg|npz)", p)
                              for p in paths), "Ugyldig referencesti")
    actual = checksums()
    require(actual == (ROOT / "SHA256SUMS").read_text(encoding="utf-8"), "Arkivet afviger fra SHA256SUMS")
    for name, row in INDEX.items():
        check_row(name, row)
    for file in ("Originaler.json", "Foerste-seks.json", "Seks-i-traek.json"):
        for step in json.loads((SAL / file).read_bytes()):
            target = SAL / step["file"] if file == "Originaler.json" else SAL / "Markeringer" / step["file"]
            require(digest(target) == step["sha256"], f"Forkert SHA-256 • {target.name}")
    print(f"OK • {len(actual.splitlines())} arkivfiler • {len(INDEX)} guldbaner med kode • "
          f"{sum(len(r['log']) for r in INDEX.values())} guldlogge • {len(list(saloon_steps()))} Saloon-trin")


def new_rounds(source):
    require((source / "Makrooversigt.md").is_file(), "Uventet kildemappe")
    # Griffin shares a folder. Alien groups its numbered runs by difficulty.
    known = {Path(row.get("kildemappe", name)) /
             row.get("kilderunde", (ROOT / log).relative_to(ARCHIVE).parts[1])
             for name, row in INDEX.items() for log in row["log"]}
    folders = [*source.glob("*/Guldrunde-*"), *source.glob("Alien/*/*-guld-*"),
               *source.glob("Griffin-*/Guld/*"), *source.glob("Griffin-*/*/Guld/*")]
    # Standalone exports can also be mirrored into the common archive under
    # a different folder name. Identify copies by the actual completion frame.
    for folder in sorted(folders):
        if folder.is_dir() and folder.relative_to(source) not in known:
            maze = folder.relative_to(source).parts[0] == "Griffin-Maze"
            group, level = folder.relative_to(source).parts[:2]
            if group in ("Griffin-Villa", "Griffin-Villa-Intermediate"):
                from motor import villa_intermediate as villa
                logs = [p for p in folder.rglob("input*.json") if p.is_file()]
                if ((level in ("Guld", "Intermediate") or folder.parent == source / villa.COURSE)
                        and len(logs) == 1 and digest(logs[0]) == villa.SOURCE_SHA256
                        and any(digest(p) == villa.RESULT_SHA256 for p in folder.rglob("resultat*.jpg"))):
                    continue
                print("Kontrollér", folder.relative_to(source).as_posix())
                continue
            if group in ("Griffin-Compound", "Griffin-Compound-Intermediate", "Griffin-Compound-Advanced",
                         "Griffin-Compound-Master"):
                from motor import compound_advanced, compound_intermediate, compound_master
                images = [p for p in folder.rglob("*.jpg")
                          if p.name in ("tid1.jpg", "efter09.jpg") or p.name.startswith("resultat")]
                logs = [p for p in folder.rglob("input*.json") if p.is_file()]
                photo = digest(images[0]) if len(images) == 1 else None
                courses = ((compound_intermediate, compound_intermediate.SOURCE_HASHES),
                           (compound_advanced, (compound_advanced.SOURCE_SHA256,)),
                           (compound_master, (compound_master.SOURCE_SHA256,)))
                if any(photo == course.RESULT_SHA256
                       and group in ("Griffin-Compound", course.COURSE)
                       and (level in ("Guld", course.COURSE.split("-")[-1]) or folder.parent == source / course.COURSE)
                       and sorted(map(digest, logs)) == sorted(hashes)
                       for course, hashes in courses):
                    continue
                print("Kontrollér", folder.relative_to(source).as_posix())
                continue
            if folder.parent == source / "Griffin-Loop/Advanced/Guld":
                from motor.loop_advanced import RESULT_SHA256, SOURCE_SHA256
            elif folder.parent == source / "Zombie-Advanced":
                from motor.zombie_advanced import RESULT_SHA256, SOURCE_SHA256
            elif folder.parent == source / "Zombie-Master":
                from motor.zombie_master import RESULT_SHA256, SOURCE_SHA256
            elif folder.parent == source / "Saloon-Advanced":
                from motor.saloon_advanced import RESULT_SHA256, SOURCE_SHA256
            elif maze:
                from motor import maze_advanced, maze_intermediate, maze_master
                level = folder.relative_to(source).parts[1]
                pairs = {(course.RESULT_SHA256, course.SOURCE_SHA256)
                         for course in (maze_intermediate, maze_advanced, maze_master)
                         if level in ("Guld", course.COURSE.rsplit("-", 1)[1])}
            elif folder.relative_to(source).parts[0] == "Griffin-Hook":
                from motor.hook_data import RESULT_SHA256, SOURCE_SHA256
            else:
                print("Kontrollér", folder.relative_to(source).as_posix())
                continue
            images = [p for p in folder.rglob("resultat*.jpg") if p.is_file()]
            if maze:
                images.extend(p for p in folder.rglob("ud_maal.jpg") if p.is_file())
            else:
                pairs = {(RESULT_SHA256, SOURCE_SHA256)}
            logs = [p for p in folder.rglob("input*.json") if p.is_file()]
            if len(images) == len(logs) == 1 and images[0].parent == logs[0].parent:
                if (digest(images[0]), digest(logs[0])) in pairs:
                    continue
            print("Kontrollér", folder.relative_to(source).as_posix())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="action")
    cmd.add_parser("tjek", help="Kontrollér kode, JSON, kontrolsummer og guldkatalog")
    image = cmd.add_parser("aflaes", help="Læs pointpanelet i dit eget spilbillede offline")
    image.add_argument("fil", type=Path)
    show = cmd.add_parser("vis", help="Se resultat og log uden PS5")
    show.add_argument("bane", choices=list(INDEX))
    show.add_argument("--alle", action="store_true", help="Udskriv alle observationer")
    steps = cmd.add_parser("trin", help="Vis controllerdata for et Saloon-trin fra samlingen")
    steps.add_argument("nummer", type=int, choices=range(1, 13))
    diff = cmd.add_parser("nye", help="Find nye guldrundemapper uden at ændre noget")
    diff.add_argument("mappe", type=Path)
    args = parser.parse_args()
    if args.action == "tjek":
        check()
    elif args.action == "aflaes":
        import cv2
        from motor.arcade_score import read_hud
        picture = cv2.imread(str(args.fil))
        require(picture is not None and picture.shape == (720, 1280, 3), "Brug 1280 × 720.")
        hud = read_hud(picture)
        if hud.score is None:
            shifted = picture.copy()
            shifted[40:, 1110:] = picture[:-40, 1110:]
            hud = read_hud(shifted)
        require(hud.score is not None, "Ingen entydig pointaflæsning")
        print(f"Point {hud.score} • multiplikator {hud.multiplier or '?'} • "
              f"resterende ms {hud.time_ms if hud.time_ms is not None else '?'}")
    elif args.action == "vis":
        row = INDEX[args.bane]
        size = check_row(args.bane, row)
        print(f"{args.bane} • {fmt(row)} • guldgrænse {fmt(row,'guld')} • {size} observationer")
        print(row["note"], *row.get("koder", [row["kode"]]), *row["log"], sep="\n")
        if args.alle:
            for event in events_for(args.bane, row):
                print(json.dumps(event, ensure_ascii=False))
    elif args.action == "trin":
        step, segment = list(saloon_steps())[args.nummer - 1]
        print(f"Saloon • trin {args.nummer} • {step['session']} • point {step['points']}")
        for event in segment["events"]:
            print(f"{event['t_ms']:9.3f} ms  {event['controller']:<8}", *event["values"])
    elif args.action == "nye":
        new_rounds(args.mappe)
    else:
        for name, row in INDEX.items():
            print(f"{name:22} {fmt(row):>15}    {row['kode']}")


if __name__ == "__main__":
    try:
        main()
    except (ModuleNotFoundError, OSError, ValueError, KeyError) as error:
        sys.exit(f"Fejl • {error}")
