"""Share the archived aiming model, frame reader and tracked input adapter."""
from pathlib import Path

archive = Path(__file__).resolve().parents[3]
ENTRY = "master"
__path__.extend([
    str(archive / "Zombie-Advanced" / "Guldrunde-9300" / "zombie"),
    str(archive / "Saloon-Advanced" / "Guldrunde-6650" / "saloon"),
    str(archive / "Griffin-Hook-Beginner" / "Guldrunde-20-201" / "griffin_hook"),
    str(archive / "Griffin-Loop-Advanced" / "Guldrunde-36-161" / "griffin_loop"),
    str(archive / "Griffin-Loop-Beginner" / "Guldrunde-29-595" / "griffin_loop"),
])
