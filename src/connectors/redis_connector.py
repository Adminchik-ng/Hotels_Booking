import logging

import redis.asyncio as redis

logger = logging.getLogger(__name__)


class RedisManager:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.redis = None

    async def connect(self):
        logging.info("RedisManager: Connection to Redis host=%s, port=%s", self.host, self.port)
        self.redis = await redis.Redis(host=self.host, port=self.port)
        logging.info("RedisManager: Successful connected to Redis host=%s, port=%s", self.host, self.port)

    async def close(self):
        logging.info("RedisManager: Closing Redis connection")
        if self.redis:
            await self.redis.close()

    async def set(self, key: str, value: str, expire: int = None):
        logging.debug("RedisManager: Setting key=%s, value=%s, expire=%s", key, value, expire)
        if expire:
            await self.redis.set(key, value, expire)
        else:
            await self.redis.set(key, value)

    async def get(self, key: str):
        logging.debug("RedisManager: Getting key=%s", key)
        return await self.redis.get(key)

    async def delete(self, key: str):
        logging.debug("RedisManager: Deleting key=%s", key)
        await self.redis.delete(key)
