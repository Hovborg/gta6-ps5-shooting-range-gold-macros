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
        yield importlib.import_module(name + ".spil")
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
            if not refs.menu(capture(still).bgr):
                level = script.parents[2].name.split("-")[-1]
                raise ValueError(f"Vælg Restart Challenge på Loop {level}.")
            return still.tap("cross", .083)
        with exclusive(local.ROOT / "lokalt" / "loop"), local.viewer() as pad:
            # The Loop adapter serializes frame and movement calls on this one
            # verified client. It also checks STOP and F9 during each segment.
            return game.run(pad.ps, refs)
