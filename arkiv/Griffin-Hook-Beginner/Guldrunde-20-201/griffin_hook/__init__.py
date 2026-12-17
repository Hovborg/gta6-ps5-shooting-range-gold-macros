"""Hook uses the archived Loop viewer, compass, aiming sensors and wheel model."""
from pathlib import Path

# Load shared readers inside this attempt's package. Keep Hook's own
# movement, aiming and station code ahead of the Loop versions.
archive = Path(__file__).resolve().parent.parents[2]
__path__.extend([
    str(archive / "Griffin-Loop-Advanced" / "Guldrunde-36-161" / "griffin_loop"),
    str(archive / "Griffin-Loop-Beginner" / "Guldrunde-29-595" / "griffin_loop"),
])
