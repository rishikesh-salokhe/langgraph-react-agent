"""Access code and request limits, to stop strangers spending your API credits."""
import os
import time
import hmac
import threading
from collections import deque

from fastapi import Header, HTTPException, Request

ACCESS_CODE = os.getenv("ACCESS_CODE", "")  # empty means no code is asked for
PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "20"))
PER_DAY = int(os.getenv("DAILY_REQUEST_LIMIT", "500"))  # all visitors together

# Counts live in memory: they reset on restart and are not shared between workers
_lock = threading.Lock()
_recent: dict[str, deque] = {}
_day = [0, 0]  # [day number, requests used]


def guard(request: Request, x_access_code: str = Header(default="")):
    ip = request.client.host if request.client else "unknown"
    now = time.time()

    with _lock:
        # Forget visitors with nothing in the last minute
        for key in [k for k, q in _recent.items() if now - q[-1] >= 60]:
            del _recent[key]
        hits = _recent.setdefault(ip, deque())
        while hits and now - hits[0] >= 60:
            hits.popleft()
        if len(hits) >= PER_MINUTE:
            raise HTTPException(429, "Too many requests. Please wait a minute.")
        hits.append(now)  # counted before the code check, which also slows guessing

    if ACCESS_CODE and not hmac.compare_digest(x_access_code.encode(), ACCESS_CODE.encode()):
        raise HTTPException(401, "Access code required.")

    with _lock:
        today = int(now // 86400)
        if _day[0] != today:
            _day[:] = [today, 0]
        if _day[1] >= PER_DAY:
            raise HTTPException(429, "Daily limit reached. Please try again tomorrow.")
        _day[1] += 1
