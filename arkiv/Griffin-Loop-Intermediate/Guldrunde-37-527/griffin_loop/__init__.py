"""Load the shared Loop controls from the published Beginner archive only."""
from pathlib import Path

# Keep one implementation of the viewer, map, camera and station checks.
# Imports remain confined to the launcher's temporary package.
shared = (Path(__file__).resolve().parent.parents[2] / "Griffin-Loop-Beginner"
          / "Guldrunde-29-595" / "griffin_loop")
__path__.append(str(shared))
