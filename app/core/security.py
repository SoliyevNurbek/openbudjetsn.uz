import hashlib
import time
from collections import defaultdict
from typing import DefaultDict


class SimpleRateLimiter:
    def __init__(self, limit_per_minute: int) -> None:
        self.limit_per_minute = limit_per_minute
        self._buckets: DefaultDict[int, list[float]] = defaultdict(list)

    def allow(self, actor_id: int) -> bool:
        now = time.time()
        bucket = [ts for ts in self._buckets[actor_id] if now - ts < 60]
        self._buckets[actor_id] = bucket
        if len(bucket) >= self.limit_per_minute:
            return False
        bucket.append(now)
        return True


def stable_dedupe_key(*parts: str) -> str:
    joined = "::".join(parts)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()
