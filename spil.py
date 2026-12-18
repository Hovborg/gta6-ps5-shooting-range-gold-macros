"""Prøv én arkiveret bane. Kun --live med den kontrollerede klient tillader input."""
import argparse
import json
from pathlib import Path
import runpy
import sys

from baner import INDEX, ROOT, check_row

MOTOR = ROOT / "motor"
sys.path.insert(0, str(MOTOR))
import lokale_filer as local


def references(name, refs):
    files = json.loads((ROOT / "referencer.json").read_bytes())[name]
    if name.startswith(("Cops-", "Hunting-")):
        if (refs / "timing_live" / "saloon315.npz").is_file():
            files.extend(["timing_live/saloon315.npz", "timing_live/000905_round100/20c.png"])
        else:
            files.extend(["timing_live/" + s + ".png" for s in ("enkelt", "dobbelt", "resultat")])
    return sorted(set(files))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("bane", choices=list(INDEX))
    parser.add_argument("--data", type=Path, default=ROOT / "lokalt" / "work",
                        help="Lokal datamappe med banernes referencer")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--filer", action="store_true", help="Vis kendte referencefiler uden forbindelse")
    mode.add_argument("--billede", type=Path, help="Prøv åbningen på ét billede uden controller")
    mode.add_argument("--live", type=Path, metavar="PSCONNECTOR.PY",
                      help="Send input til det aktive lokale PS5-vindue. Kontrollér bane og niveau først.")
    args = parser.parse_args(argv)
    if (ROOT / "work").exists() or (ROOT / "work").is_symlink():
        raise ValueError("Flyt mappen work ud af projektroden. Brug lokalt/work som datamappe.")
    row = INDEX[args.bane]
    check_row(args.bane, row)
    files = references(args.bane, args.data)
    missing = [file for file in files if not (args.data / file).is_file()]
    if args.filer:
        for file in files:
            print("mangler" if file in missing else "     OK", file)
        print(f"{len(missing)} af {len(files)} kendte filer mangler.")
        return
    if missing:
        raise ValueError(f"{len(missing)} lokale referencer mangler, bl.a. {missing[0]}. "
                         "Se --filer og docs/opsaetning.md.")
    local.configure(args.data, args.live, args.billede)
    local.guard()
    if args.bane in ("Griffin-Loop-Beginner", "Griffin-Loop-Intermediate",
                     "Griffin-Loop-Advanced", "Griffin-Hook-Beginner", "Griffin-Maze-Intermediate",
                     "Griffin-Maze-Advanced", "Griffin-Maze-Master", "Griffin-Compound-Intermediate",
                     "Griffin-Compound-Advanced", "Griffin-Compound-Master",
                     "Griffin-Villa-Intermediate", "Saloon-Advanced",
                     "Zombie-Advanced", "Zombie-Master"):
        from motor.loop_player import play
        return play(ROOT / row["kode"], args.billede, args.live)
    if args.bane.startswith("Alien-"):
        from alien import Screens
        screens = Screens(args.data, args.bane.split("-")[1])
        if args.billede is not None:
            from frames import capture
            picture = local.Still(args.billede)
            screens.require_map(capture(picture))
            return picture.tap("right", .085)
        if args.live is None:
            raise ValueError("Brug --billede til offlineprøven.")
        # Serialise direct and agent launches independently of the agent's turn lock.
        from motor.ai_session import exclusive
        with exclusive(ROOT / "lokalt" / "alien"), local.viewer() as pad:
            return runpy.run_path(str(ROOT / row["kode"]))["run"](pad, screens)
    griffin = args.bane.startswith("Griffin-3-Point-")
    master = args.bane == "Hunting-Master"
    saloon = args.bane in ("Saloon-Intermediate", "Saloon-Master")
    if (args.bane == "Saloon-Beginner" or saloon or griffin or master) and args.billede is not None:
        # A still image cannot pass the live macro's two-frame freshness check.
        # Check the same retry region without loading any archived scripts.
        from frames import capture
        from ui import (SaloonBeginner, SaloonIntermediate, SaloonMaster,
                        require_griffin_retry, require_hunting_master_retry)
        picture = local.Still(args.billede)
        frame = capture(picture)
        if args.bane == "Saloon-Master":
            SaloonMaster().require_retry(frame)
            return picture.tap("cross", .084)
        if saloon:
            SaloonIntermediate().require_retry(frame)
            return picture.tap("cross", .083)
        if master:
            require_hunting_master_retry(frame)
            return picture.tap("cross", .08)
        if griffin:
            require_griffin_retry(frame, args.bane.rsplit("-", 1)[1])
        else:
            SaloonBeginner().require_retry(frame)
        return picture.tap("cross", .085)
    # De fælles moduler ligger i tidligere runders mapper. Niveauets udgave har førsteprioritet.
    script = ROOT / row["kode"]
    shared = ["Market-Intermediate", "Market-Advanced", "Hunting-Beginner",
              "Hunting-Advanced", "Cops-Master"]
    if args.bane == "Griffin-3-Point-Advanced":
        # This version has its own helpers. Market also uses the module name advanced.
        shared = []
    elif saloon:
        shared.extend(["Saloon-Beginner", "Hunting-Master"])
        if args.bane == "Saloon-Master":
            shared.append("Saloon-Intermediate")
    elif griffin or master:
        shared.append("Saloon-Beginner")
    paths = [script.parent, *((ROOT / INDEX[name]["kode"]).parent for name in shared)]
    sys.path[1:1] = [str(path) for path in dict.fromkeys(paths)]
    import session
    session.Session.saw_start = False
    if shared:
        import fruit
        import check_market_frames
        # Hold data ude af Pythons importsti, også når billeder og kildetekst ligger sammen.
        fruit.archive = check_market_frames.read
    if args.live is None:
        session.Session.save = lambda self: None
        print("Offlineprøve • ingen forbindelse til PS5")
    if args.bane.startswith("Hunting-") and not master:
        from hunting import play
        play(args.bane)
    else:
        sys.argv = [str(script), "retry"] if griffin or master or saloon else [str(script), "0", "retry"]
        runpy.run_path(str(script), run_name="__main__")
    if args.live is None:
        raise ValueError("Ingen startkommando foreslået. Kontrollér menu og niveau.")
    return session.Session.saw_start


if __name__ == "__main__":
    try:
        main()
    except local.OfflineStop as done:
        print(done)
    except KeyboardInterrupt:
        sys.exit("Stoppet.")
    except (ModuleNotFoundError, OSError, RuntimeError, ValueError) as error:
        sys.exit(f"Afbrudt • {error}")
