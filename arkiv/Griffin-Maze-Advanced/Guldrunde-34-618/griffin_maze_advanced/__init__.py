"""Reuse the archived Maze route and readers in an isolated module namespace."""
from pathlib import Path

ENTRY = "advanced"
archive = Path(__file__).resolve().parents[3]
__path__.extend([
    str(archive / "Griffin-Maze-Intermediate" / "Guldrunde-34-277" / "griffin_maze"),
    str(archive / "Griffin-Hook-Beginner" / "Guldrunde-20-201" / "griffin_hook"),
    str(archive / "Griffin-Loop-Advanced" / "Guldrunde-36-161" / "griffin_loop"),
    str(archive / "Griffin-Loop-Beginner" / "Guldrunde-29-595" / "griffin_loop"),
])
