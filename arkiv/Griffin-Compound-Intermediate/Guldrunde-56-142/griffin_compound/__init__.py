"""Load HDMI, targeting and navigation helpers in a fresh namespace per run."""

from pathlib import Path

ENTRY = "compound"
archive = Path(__file__).resolve().parents[3]
__path__.extend(
    [
        str(archive / "Griffin-Maze-Advanced" / "Guldrunde-34-618" / "griffin_maze_advanced"),
        str(archive / "Griffin-Maze-Intermediate" / "Guldrunde-34-277" / "griffin_maze"),
        str(archive / "Griffin-Hook-Beginner" / "Guldrunde-20-201" / "griffin_hook"),
        str(archive / "Griffin-Loop-Advanced" / "Guldrunde-36-161" / "griffin_loop"),
        str(archive / "Griffin-Loop-Beginner" / "Guldrunde-29-595" / "griffin_loop"),
    ]
)
