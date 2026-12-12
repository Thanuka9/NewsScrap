"""Keep Windows from sleeping or hibernating while a long job runs; the screen may still lock and turn off.

    pythonw scripts/keep_awake.py --while-pid 157972     # until that process exits
    python  scripts/keep_awake.py --hours 12             # for a fixed time

retrain_models.py asks for this itself (see `stay_awake`); this script covers a run
that was already going when that was added (23 Nov 2026).
"""
from __future__ import annotations

import argparse
import ctypes
import time

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001


def stay_awake(on: bool = True) -> None:
    """Hold (or release) the 'system required' state for the calling thread's process."""
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if on else 0))
    except AttributeError:  # not Windows
        pass


def alive(pid: int) -> bool:
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(handle)
    return code.value == 259  # STILL_ACTIVE


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--while-pid', type=int)
    p.add_argument('--hours', type=float)
    a = p.parse_args()
    end = time.time() + a.hours * 3600 if a.hours else None
    stay_awake(True)
    try:
        while (a.while_pid and alive(a.while_pid)) or (end and time.time() < end):
            time.sleep(60)
    finally:
        stay_awake(False)


if __name__ == '__main__':
    main()
