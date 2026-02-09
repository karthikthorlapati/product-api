import redis
import json
from .config import settings

# Setup Redis connection
# decode_responses=True converts bytes to strings automatically
redis_client = redis.Redis(
    host=settings.REDIS_HOST, 
    port=settings.REDIS_PORT, 
    decode_responses=True
)

def get_cached_product(product_id: str):
    try:
        data = redis_client.get(f"product:{product_id}")
        if data:
            return json.loads(data)
        return None
    except redis.ConnectionError:
        # Graceful fallback: Database will handle it if Redis is down
        return None

def set_cached_product(product_data: dict):
    try:
        # SETEX sets the value with an Expiration (TTL)
        redis_client.setex(
            f"product:{product_data['id']}",
            settings.CACHE_TTL,
            json.dumps(product_data)
        )
    except redis.ConnectionError:
        pass

def invalidate_cache(product_id: str):
    try:
        redis_client.delete(f"product:{product_id}")
    except redis.ConnectionError:
        pass