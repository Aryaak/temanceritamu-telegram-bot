"""
Matchmaking utility — mendukung dua mode:
  - RedisMatchmaker  : queue berbasis Redis (persistent, cocok untuk production)
  - MemoryMatchmaker : queue berbasis RAM   (tanpa Redis, cocok untuk development)

Mode dipilih otomatis berdasarkan USE_REDIS di .env
"""
import asyncio
from config import config


# ─── Redis-based Matchmaker ────────────────────────────────────────────────────

class RedisMatchmaker:
    def __init__(self, redis_url: str):
        import redis.asyncio as redis_lib
        self._redis = redis_lib.from_url(redis_url, decode_responses=True)
        self.queue_key = "queue:1on1"
        self.cooldown_prefix = "cooldown:"

    async def add_to_queue(self, user_uuid: str):
        await self._redis.rpush(self.queue_key, user_uuid)

    async def remove_from_queue(self, user_uuid: str):
        await self._redis.lrem(self.queue_key, 0, user_uuid)

    async def find_match(self, user_uuid: str) -> str | None:
        queue_len = await self._redis.llen(self.queue_key)
        if queue_len < 1:
            return None

        for i in range(queue_len):
            partner_uuid = await self._redis.lindex(self.queue_key, i)
            if not partner_uuid or partner_uuid == user_uuid:
                continue

            if config.ENABLE_MATCH_COOLDOWN:
                cooldown_key = f"{self.cooldown_prefix}{min(user_uuid, partner_uuid)}:{max(user_uuid, partner_uuid)}"
                if await self._redis.exists(cooldown_key):
                    continue

            await self.remove_from_queue(user_uuid)
            await self.remove_from_queue(partner_uuid)
            return partner_uuid

        return None

    async def set_cooldown(self, user_a_uuid: str, user_b_uuid: str, duration: int = 300):
        if not config.ENABLE_MATCH_COOLDOWN:
            return
        key = f"{self.cooldown_prefix}{min(user_a_uuid, user_b_uuid)}:{max(user_a_uuid, user_b_uuid)}"
        await self._redis.set(key, "1", ex=duration)


# ─── In-Memory Matchmaker ──────────────────────────────────────────────────────

class MemoryMatchmaker:
    def __init__(self):
        self._queue: list[str] = []
        self._cooldowns: dict[str, float] = {}
        self._lock = asyncio.Lock()

    async def add_to_queue(self, user_uuid: str):
        async with self._lock:
            if user_uuid not in self._queue:
                self._queue.append(user_uuid)

    async def remove_from_queue(self, user_uuid: str):
        async with self._lock:
            self._queue = [u for u in self._queue if u != user_uuid]

    async def find_match(self, user_uuid: str) -> str | None:
        import time
        async with self._lock:
            now = time.time()
            for partner_uuid in self._queue:
                if partner_uuid == user_uuid:
                    continue

                if config.ENABLE_MATCH_COOLDOWN:
                    cooldown_key = f"{min(user_uuid, partner_uuid)}:{max(user_uuid, partner_uuid)}"
                    if self._cooldowns.get(cooldown_key, 0) > now:
                        continue

                self._queue = [u for u in self._queue if u not in (user_uuid, partner_uuid)]
                return partner_uuid

        return None

    async def set_cooldown(self, user_a_uuid: str, user_b_uuid: str, duration: int = 300):
        if not config.ENABLE_MATCH_COOLDOWN:
            return
        import time
        key = f"{min(user_a_uuid, user_b_uuid)}:{max(user_a_uuid, user_b_uuid)}"
        self._cooldowns[key] = time.time() + duration


# ─── Factory ───────────────────────────────────────────────────────────────────

if config.USE_REDIS:
    matchmaker = RedisMatchmaker(config.REDIS_URL)
else:
    matchmaker = MemoryMatchmaker()
