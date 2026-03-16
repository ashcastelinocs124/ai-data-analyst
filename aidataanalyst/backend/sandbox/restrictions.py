BLOCKED_MODULES = [
    "subprocess", "shutil", "socket", "http", "urllib",
    "ftplib", "smtplib", "telnetlib", "xmlrpc",
    "ctypes", "multiprocessing", "signal",
]

# Libraries that are allowed for data science work.  Pre-importing them
# before the restricted-import hook is installed lets their internal
# dependencies (e.g. pandas -> subprocess, matplotlib -> urllib.parse)
# land in sys.modules so the hook never intercepts them.
ALLOWED_PREIMPORTS = [
    "pandas",
    "numpy",
    "matplotlib",
    "matplotlib.pyplot",
]

PREAMBLE = '''
import sys as _sys

# --- Pre-import allowed libraries so their internal deps are fully loaded ---
for _mod in {allowed_preimports}:
    try:
        __import__(_mod)
    except ImportError:
        pass  # library not installed -- ignore

# --- Evict blocked modules from sys.modules so user code cannot access them,
#     while allowed libraries retain their direct object references. ---
BLOCKED = {blocked}
for _b in list(_sys.modules):
    if _b.split('.')[0] in BLOCKED:
        del _sys.modules[_b]

# --- Install the restricted-import hook ---
_original_import = __builtins__.__import__ if hasattr(__builtins__, '__import__') else __import__

def _restricted_import(name, *args, **kwargs):
    top = name.split('.')[0]
    if top in BLOCKED:
        raise ImportError(f"Import of '{{name}}' is blocked for security")
    return _original_import(name, *args, **kwargs)

import builtins
builtins.__import__ = _restricted_import

import os as _os
for _attr in ['system', 'popen', 'exec', 'execl', 'execle', 'execlp',
              'execv', 'execve', 'execvp', 'execvpe', 'fork', 'kill',
              'remove', 'unlink', 'rmdir']:
    if hasattr(_os, _attr):
        delattr(_os, _attr)
'''


def get_preamble() -> str:
    blocked_str = "{" + ", ".join(f'"{m}"' for m in BLOCKED_MODULES) + "}"
    preimports_str = repr(ALLOWED_PREIMPORTS)
    return PREAMBLE.format(blocked=blocked_str, allowed_preimports=preimports_str)
