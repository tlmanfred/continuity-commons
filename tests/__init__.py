"""Test package.

Exists so that `python3 -m unittest tests.test_validate...` works as documented.
"""

import os

# The validator is exercised as a subprocess in two dozen cases. Setting the
# hash seed makes each of those subprocesses skip re-hashing site-packages,
# which is most of the wall time in a constrained sandbox.
os.environ.setdefault("PYTHONHASHSEED", "0")
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
