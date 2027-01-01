"""The common tasks, all in one namespace."""
import os
import sys
from pathlib import Path

from build import *  # noqa: F401,F403
from logs import *  # noqa: F401,F403
from unpack import *  # noqa: F401,F403


def queue(*args):
    """run a command on threads shared by all: queue 4-12|N|short|first N COMMAND..."""
    os.execv(sys.executable, [sys.executable, Path(__file__).with_name("slots.py"), *args])
