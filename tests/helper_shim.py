"""Test-only: run a quorum helper with its scratch root moved under a test's tmp_path.

The helpers resolve the scratch folder literally (`/tmp` on POSIX), so no
environment variable can redirect a subprocess. This shim loads the helper,
points its `scratch_root()` at `QUORUM_TEST_SCRATCH_ROOT`, and runs its `main()`.

    python helper_shim.py <helper.py> [helper args...]

It is never shipped and the helpers know nothing about it.
"""

import importlib.util
import os
import sys
from pathlib import Path

script = sys.argv[1]
spec = importlib.util.spec_from_file_location("quorum_helper_under_test", script)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
root = Path(os.environ["QUORUM_TEST_SCRATCH_ROOT"])
helper.scratch_root = lambda: root
sys.argv = [script, *sys.argv[2:]]
sys.exit(helper.main())
