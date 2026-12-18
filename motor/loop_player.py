"""Load one archive package without putting any reference directory on sys.path."""
from contextlib import contextmanager
import importlib.util
import sys
from uuid import uuid4

import lokale_filer as local


@contextmanager
def package(folder):
    # The image cache belongs to one run, even if a caller changes --data.
    name = "_griffin_loop_" + uuid4().hex
    spec = importlib.util.spec_from_file_location(name, folder / "__init__.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
        yield importlib.import_module(name + "." + getattr(module, "ENTRY", "spil"))
    finally:
        for key in list(sys.modules):
            if key == name or key.startswith(name + "."):
                del sys.modules[key]


def play(script, picture, client):
    from frames import capture
    from motor.ai_session import exclusive

    if picture is None and client is None:
        raise ValueError("Brug --billede til offlineprøven.")
    with package(script.parent) as game:
        refs = game.References()
        if picture is not None:
            still = local.Still(picture)
            frame = capture(still).bgr
            if script.parents[2].name in ("Griffin-Compound-Intermediate", "Griffin-Compound-Master"):
                if not refs.menu(frame):
                    level = script.parents[2].name.split("-")[-1]
                    raise ValueError(f"Markér Map ved startlinjen på Compound {level}.")
                # Still.tap treats Options as an error recovery on older courses.
                raise local.OfflineStop(f"Første foreslåede input {game.RESUME}. Intet sendt.")
            if script.parents[2].name == "Zombie-Master":
                if not refs.menu(frame):
                    raise ValueError("Vis ZOMBIE - MASTER COMPLETE med Restart.")
                return still.stick("right", 0, 1)
            if script.parents[2].name in ("Saloon-Advanced", "Zombie-Advanced"):
                if not refs.menu(frame):
                    course = script.parents[2].name.split("-")[0].upper()
                    raise ValueError(f"Vis {course} - ADVANCED COMPLETE med Restart.")
                return still.stick("right", .5, 0)
            if not refs.menu(frame):
                course = script.parents[2].name.removeprefix("Griffin-").replace("-", " ")
                raise ValueError(f"Vælg Restart Challenge på {course}.")
            return still.tap("cross", .083)
        with exclusive(local.ROOT / "lokalt" / "loop"), local.viewer() as pad:
            # The shared viewer adapter serializes frame and movement calls on this one
            # verified client. It also checks STOP and F9 during each segment.
            result = game.run(pad.ps, refs)
            # The archived Advanced entry raises on every unconfirmed exit.
            # Its only normal return follows the COMPLETE check in ben8.
            if result is None and script.parents[2].name == "Griffin-Loop-Advanced":
                return True
            return result
