import redis.asyncio as aioredis


r = aioredis.Redis(host='localhost', port=6379, decode_responses=True)

