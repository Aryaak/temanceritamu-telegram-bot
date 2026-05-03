import redis.asyncio as redis
from config import config
import time

class Matchmaker:
    def __init__(self, redis_url: str):
        self.redis = redis.from_url(redis_url, decode_responses=True)
        self.queue_key = "queue:1on1"
        self.cooldown_prefix = "cooldown:"

    async def add_to_queue(self, user_uuid: str):
        await self.redis.rpush(self.queue_key, user_uuid)

    async def remove_from_queue(self, user_uuid: str):
        await self.redis.lrem(self.queue_key, 0, user_uuid)

    async def find_match(self, user_uuid: str) -> str | None:
        # Simple FIFO with anti-repeat
        # 1. Get all users in queue
        queue_len = await self.redis.llen(self.queue_key)
        if queue_len < 1:
            return None

        # Iterate through queue to find someone who isn't the user and isn't on cooldown
        for i in range(queue_len):
            partner_uuid = await self.redis.lindex(self.queue_key, i)
            if not partner_uuid:
                continue
            
            if partner_uuid == user_uuid:
                continue

            # Check cooldown if enabled
            if config.ENABLE_MATCH_COOLDOWN:
                cooldown_key = f"{self.cooldown_prefix}{min(user_uuid, partner_uuid)}:{max(user_uuid, partner_uuid)}"
                if await self.redis.exists(cooldown_key):
                    continue

            # Found a match! Remove both from queue
            await self.remove_from_queue(user_uuid)
            await self.remove_from_queue(partner_uuid)
            
            return partner_uuid
        
        return None

    async def set_cooldown(self, user_a_uuid: str, user_b_uuid: str, duration: int = 300):
        if not config.ENABLE_MATCH_COOLDOWN:
            return
            
        key = f"{self.cooldown_prefix}{min(user_a_uuid, user_b_uuid)}:{max(user_a_uuid, user_b_uuid)}"
        await self.redis.set(key, "1", ex=duration)

matchmaker = Matchmaker(config.REDIS_URL)
