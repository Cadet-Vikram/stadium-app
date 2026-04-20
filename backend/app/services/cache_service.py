import redis
import json
import os
from dotenv import load_dotenv
from functools import wraps
from typing import Any, Optional, Callable
import logging

load_dotenv()

logger = logging.getLogger(__name__)

class RedisCache:
    """Redis caching service for crowd management system."""

    def __init__(self):
        """Initialize Redis connection."""
        redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379')
        try:
            self.client = redis.from_url(redis_url, decode_responses=True)
            # Test connection
            self.client.ping()
            logger.info("✅ Redis connected successfully")
        except Exception as e:
            logger.error(f"❌ Failed to connect to Redis: {e}")
            self.client = None

    def is_connected(self) -> bool:
        """Check if Redis is connected."""
        if not self.client:
            return False
        try:
            self.client.ping()
            return True
        except Exception:
            return False

    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """
        Set a key-value pair in Redis.

        Args:
            key: Cache key
            value: Value to cache (will be JSON serialized)
            ttl: Time to live in seconds (default: 1 hour)

        Returns:
            Success status
        """
        if not self.client:
            return False

        try:
            json_value = json.dumps(value)
            self.client.setex(key, ttl, json_value)
            logger.debug(f"Cache set: {key} (TTL: {ttl}s)")
            return True
        except Exception as e:
            logger.error(f"Cache set error for key {key}: {e}")
            return False

    def get(self, key: str) -> Optional[Any]:
        """
        Get a value from Redis cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if not found
        """
        if not self.client:
            return None

        try:
            value = self.client.get(key)
            if value:
                logger.debug(f"Cache hit: {key}")
                return json.loads(value)
            logger.debug(f"Cache miss: {key}")
            return None
        except Exception as e:
            logger.error(f"Cache get error for key {key}: {e}")
            return None

    def delete(self, key: str) -> bool:
        """
        Delete a key from Redis cache.

        Args:
            key: Cache key

        Returns:
            Success status
        """
        if not self.client:
            return False

        try:
            self.client.delete(key)
            logger.debug(f"Cache deleted: {key}")
            return True
        except Exception as e:
            logger.error(f"Cache delete error for key {key}: {e}")
            return False

    def clear_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching a pattern.

        Args:
            pattern: Redis pattern (e.g., "crowd:*")

        Returns:
            Number of keys deleted
        """
        if not self.client:
            return 0

        try:
            keys = self.client.keys(pattern)
            if keys:
                deleted = self.client.delete(*keys)
                logger.debug(f"Cache cleared pattern '{pattern}': {deleted} keys")
                return deleted
            return 0
        except Exception as e:
            logger.error(f"Cache clear pattern error for '{pattern}': {e}")
            return 0

    def increment(self, key: str, amount: int = 1, ttl: int = 3600) -> Optional[int]:
        """
        Increment a counter in Redis.

        Args:
            key: Cache key
            amount: Amount to increment
            ttl: Time to live for new keys

        Returns:
            New value or None on error
        """
        if not self.client:
            return None

        try:
            value = self.client.incr(key, amount)
            self.client.expire(key, ttl)
            return value
        except Exception as e:
            logger.error(f"Cache increment error for key {key}: {e}")
            return None

    def cache_function(self, ttl: int = 3600, key_prefix: str = ""):
        """
        Decorator for caching function results.

        Args:
            ttl: Time to live in seconds
            key_prefix: Prefix for cache keys

        Usage:
            @cache_service.cache_function(ttl=600, key_prefix="predictions")
            def expensive_function(user_id):
                return expensive_computation()
        """
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                # Create cache key from function name and arguments
                cache_key = f"{key_prefix or func.__name__}:{str(args)}:{str(kwargs)}"
                cache_key = cache_key.replace(" ", "")

                # Try to get from cache
                cached = self.get(cache_key)
                if cached is not None:
                    logger.debug(f"Using cached result for {func.__name__}")
                    return cached

                # Compute and cache
                result = func(*args, **kwargs)
                self.set(cache_key, result, ttl)
                return result

            return wrapper
        return decorator

    def get_stats(self) -> dict:
        """Get Redis cache statistics."""
        if not self.client:
            return {"connected": False}

        try:
            info = self.client.info()
            return {
                "connected": True,
                "used_memory": info.get("used_memory_human"),
                "used_memory_peak": info.get("used_memory_peak_human"),
                "total_keys": self.client.dbsize(),
                "connected_clients": info.get("connected_clients"),
            }
        except Exception as e:
            logger.error(f"Failed to get Redis stats: {e}")
            return {"connected": False}


# Global cache instance
cache_service = RedisCache()


# Convenience functions
def cache_get(key: str) -> Optional[Any]:
    """Get value from cache."""
    return cache_service.get(key)


def cache_set(key: str, value: Any, ttl: int = 3600) -> bool:
    """Set value in cache."""
    return cache_service.set(key, value, ttl)


def cache_delete(key: str) -> bool:
    """Delete key from cache."""
    return cache_service.delete(key)


def cache_function(ttl: int = 3600, key_prefix: str = ""):
    """Decorator for caching function results."""
    return cache_service.cache_function(ttl, key_prefix)
