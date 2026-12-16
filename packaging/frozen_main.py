"""Entry point for the one-file frozen builds.

Mirrors the ``task-tracker`` console script: call ``main`` and propagate its
return value as the process exit code. Not part of the installed package.
"""

import sys

from task_tracker import main

if __name__ == "__main__":
    sys.exit(main())
