import sys
from pathlib import Path

# Ensure the project root is on sys.path for tests run directly from the tests folder.
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
