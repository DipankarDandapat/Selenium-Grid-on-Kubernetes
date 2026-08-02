import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

_session_start_time = None

def pytest_sessionstart(session):
    global _session_start_time
    _session_start_time = datetime.now()
    print(f"\n{'='*60}")
    print(f"  TEST SESSION STARTED : {_session_start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

def pytest_sessionfinish(session, exitstatus):
    end_time = datetime.now()
    duration = end_time - _session_start_time
    total_seconds = int(duration.total_seconds())
    print(f"\n{'='*60}")
    print(f"  TEST SESSION STARTED : {_session_start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  TEST SESSION ENDED   : {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  TOTAL DURATION       : {total_seconds // 60}m {total_seconds % 60}s")
    print(f"{'='*60}")
