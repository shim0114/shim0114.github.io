"""Character selected for the offline render. The published preview stays Alex."""
import os
from pathlib import Path

CHARACTERS = ("alex", "steve", "creeper", "enderman")
CHARACTER = os.environ.get("WORLDPACK_HEAD", "alex")
if CHARACTER not in CHARACTERS:
    raise SystemExit(f"Unknown head {CHARACTER!r}. Choose from {', '.join(CHARACTERS)}.")

VIDEO = Path("video") / f"worldpack_{CHARACTER}_loop.mp4"
