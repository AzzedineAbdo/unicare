import logging
import time
from collections import defaultdict, deque

from fastapi import HTTPException

log = logging.getLogger("unicare.ratelimit")

LIMIT = 20          # requests
WINDOW = 60         # seconds
_hits: dict[str, deque] = defaultdict(deque)


def check(sub: str) -> None:
    now = time.time()
    q = _hits[sub]
    while q and now - q[0] > WINDOW:
        q.popleft()
    if len(q) >= LIMIT:
        log.warning("ratelimit sub=%s decision=DENY rule=rate:%d/%ds", sub, LIMIT, WINDOW)
        raise HTTPException(status_code=429, detail="Too Many Requests")
    q.append(now)