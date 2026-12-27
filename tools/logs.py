"""Reading the game's log.html."""
import sys

import config
import mod
from build import run


def log(*args):
    """show first errors of the game's log with their stacks: log [LOG_HTML] [N]"""
    args = args if args and not args[0].isdigit() else (config.log_file(), *args)
    run(sys.executable, mod.ROOT / "tools/bb_log_errors.py", *args)


def log_rows(*args):
    """show the log as text: log_rows [LOG_HTML] [--level error] [--tag SQ] [--tail N] [--all]"""
    given = args and not args[0].startswith("-")
    args = args if given else (config.log_file(), *args)
    run(sys.executable, mod.ROOT / "tools/parse_log.py", *args)
