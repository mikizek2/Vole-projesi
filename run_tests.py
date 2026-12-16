"""Small test runner for the C-role float8 module."""
import unittest
from pathlib import Path
import sys


if __name__ == "__main__":
    test_dir = Path(__file__).resolve().parent
    sys.path.insert(0, str(test_dir.parent))
    suite = unittest.defaultTestLoader.discover(str(test_dir), pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
