"""Where the repository's files are, whatever folder the code runs from."""

from pathlib import Path

# __file__ is the path of this file: its first parent is regassist/, and its second, the repository
REPOSITORY_ROOT = Path(__file__).parents[1]
DATA_DIR = REPOSITORY_ROOT / "data"
