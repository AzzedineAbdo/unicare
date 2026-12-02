import logging
import os
import time
from collections import defaultdict, deque

log = logging.getLogger("unicare.alerts")

THRESHOLD = 5      # denials
WINDOW = 60        # seconds
ALERT_FILE = os.path.join("evidence", "L7", "alerts.log")
_denials: dict[str, deque] = defaultdict(deque)


def record_denial(sub: str, rule: str) -> None:
    now = time.time()
    q = _denials[sub]
    q.append(now)
    while q and now - q[0] > WINDOW:
        q.popleft()
    if len(q) == THRESHOLD:
        line = f"ALERT sub={sub} denials={THRESHOLD} in {WINDOW}s last_rule={rule}"
        log.error(line)
        os.makedirs(os.path.dirname(ALERT_FILE), exist_ok=True)
        with open(ALERT_FILE, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {line}\n")