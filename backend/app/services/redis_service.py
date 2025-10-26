"""
Redis service for caching and session management
"""
import json
import pickle
from typing import Any, Optional, Union, List
import redis.asyncio as redis
from datetime import timedelta
import logging
from ..core.config import settings

logger = logging.getLogger(__name__)

class RedisService:
    """Enterprise Redis service for caching and session management"""

    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
        self.default_ttl = 3600  # 1 hour

    async def connect(self):
        """Initialize Redis connection"""
        try:
            self.redis_client = redis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True,
                retry_on_timeout=True,
                socket_connect_timeout=5,
                socket_timeout=5,
                health_check_interval=30
            )

            # Test connection
            await self.redis_client.ping()
            logger.info("Redis connection established")

        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self.redis_client = None

    async def disconnect(self):
        """Close Redis connection"""
        if self.redis_client:
            await self.redis_client.close()
            logger.info("Redis connection closed")

    async def is_connected(self) -> bool:
        """Check Redis connection status"""
        try:
            if not self.redis_client:
                return False
            await self.redis_client.ping()
            return True
        except Exception:
            return False

    # Basic operations
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set key-value pair with optional TTL"""
        try:
            if not self.redis_client:
                return False

            if ttl is None:
                ttl = self.default_ttl

            # Serialize value
            if isinstance(value, (dict, list)):
                serialized_value = json.dumps(value, default=str)
            else:
                serialized_value = str(value)

            await self.redis_client.setex(key, ttl, serialized_value)
            return True

        except Exception as e:
            logger.error(f"Redis SET error: {e}")
            return False

    async def get(self, key: str) -> Optional[Any]:
        """Get value by key"""
        try:
            if not self.redis_client:
                return None

            value = await self.redis_client.get(key)
            if value is None:
                return None

            # Try to deserialize JSON
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value

        except Exception as e:
            logger.error(f"Redis GET error: {e}")
            return None

    async def delete(self, key: str) -> bool:
        """Delete key"""
        try:
            if not self.redis_client:
                return False
            await self.redis_client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Redis DELETE error: {e}")
            return False

    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        try:
            if not self.redis_client:
                return False
            return await self.redis_client.exists(key) > 0
        except Exception as e:
            logger.error(f"Redis EXISTS error: {e}")
            return False

    async def expire(self, key: str, ttl: int) -> bool:
        """Set TTL for existing key"""
        try:
            if not self.redis_client:
                return False
            await self.redis_client.expire(key, ttl)
            return True
        except Exception as e:
            logger.error(f"Redis EXPIRE error: {e}")
            return False

    # Hash operations
    async def hset(self, key: str, field: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set hash field"""
        try:
            if not self.redis_client:
                return False

            if isinstance(value, (dict, list)):
                serialized_value = json.dumps(value, default=str)
            else:
                serialized_value = str(value)

            await self.redis_client.hset(key, field, serialized_value)

            if ttl:
                await self.redis_client.expire(key, ttl)

            return True

        except Exception as e:
            logger.error(f"Redis HSET error: {e}")
            return False

    async def hget(self, key: str, field: str) -> Optional[Any]:
        """Get hash field value"""
        try:
            if not self.redis_client:
                return None

            value = await self.redis_client.hget(key, field)
            if value is None:
                return None

            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value

        except Exception as e:
            logger.error(f"Redis HGET error: {e}")
            return None

    async def hgetall(self, key: str) -> dict:
        """Get all hash fields"""
        try:
            if not self.redis_client:
                return {}

            hash_data = await self.redis_client.hgetall(key)
            result = {}

            for field, value in hash_data.items():
                try:
                    result[field] = json.loads(value)
                except (json.JSONDecodeError, TypeError):
                    result[field] = value

            return result

        except Exception as e:
            logger.error(f"Redis HGETALL error: {e}")
            return {}

    async def hdel(self, key: str, *fields: str) -> bool:
        """Delete hash fields"""
        try:
            if not self.redis_client:
                return False
            await self.redis_client.hdel(key, *fields)
            return True
        except Exception as e:
            logger.error(f"Redis HDEL error: {e}")
            return False

    # Set operations
    async def sadd(self, key: str, *values: Any) -> bool:
        """Add to set"""
        try:
            if not self.redis_client:
                return False

            serialized_values = []
            for value in values:
                if isinstance(value, (dict, list)):
                    serialized_values.append(json.dumps(value, default=str))
                else:
                    serialized_values.append(str(value))

            await self.redis_client.sadd(key, *serialized_values)
            return True

        except Exception as e:
            logger.error(f"Redis SADD error: {e}")
            return False

    async def smembers(self, key: str) -> set:
        """Get all set members"""
        try:
            if not self.redis_client:
                return set()

            members = await self.redis_client.smembers(key)
            result = set()

            for member in members:
                try:
                    result.add(json.loads(member))
                except (json.JSONDecodeError, TypeError):
                    result.add(member)

            return result

        except Exception as e:
            logger.error(f"Redis SMEMBERS error: {e}")
            return set()

    async def srem(self, key: str, *values: Any) -> bool:
        """Remove from set"""
        try:
            if not self.redis_client:
                return False

            serialized_values = []
            for value in values:
                if isinstance(value, (dict, list)):
                    serialized_values.append(json.dumps(value, default=str))
                else:
                    serialized_values.append(str(value))

            await self.redis_client.srem(key, *serialized_values)
            return True

        except Exception as e:
            logger.error(f"Redis SREM error: {e}")
            return False

    # Session management
    async def set_session(self, session_id: str, user_data: dict, ttl: Optional[int] = None) -> bool:
        """Store user session"""
        if ttl is None:
            ttl = settings.access_token_expire_minutes * 60

        session_key = f"session:{session_id}"
        return await self.hset(session_key, "user_data", user_data, ttl)

    async def get_session(self, session_id: str) -> Optional[dict]:
        """Get user session"""
        session_key = f"session:{session_id}"
        return await self.hget(session_key, "user_data")

    async def delete_session(self, session_id: str) -> bool:
        """Delete user session"""
        session_key = f"session:{session_id}"
        return await self.delete(session_key)

    # Rate limiting
    async def increment_rate_limit(self, key: str, window: int, limit: int) -> dict:
        """Increment rate limit counter"""
        try:
            if not self.redis_client:
                return {"count": 0, "remaining": limit, "reset_time": 0}

            pipe = self.redis_client.pipeline()
            pipe.incr(key)
            pipe.expire(key, window)
            results = await pipe.execute()

            count = results[0]
            remaining = max(0, limit - count)

            return {
                "count": count,
                "remaining": remaining,
                "reset_time": window
            }

        except Exception as e:
            logger.error(f"Redis rate limit error: {e}")
            return {"count": 0, "remaining": limit, "reset_time": 0}

    # Cache management
    async def cache_user_permissions(self, user_id: str, permissions: List[str], ttl: int = 3600) -> bool:
        """Cache user permissions"""
        cache_key = f"user_permissions:{user_id}"
        return await self.set(cache_key, permissions, ttl)

    async def get_cached_user_permissions(self, user_id: str) -> Optional[List[str]]:
        """Get cached user permissions"""
        cache_key = f"user_permissions:{user_id}"
        permissions = await self.get(cache_key)
        return permissions if isinstance(permissions, list) else None

    async def invalidate_user_cache(self, user_id: str) -> bool:
        """Invalidate all user-related cache"""
        patterns = [
            f"user_permissions:{user_id}",
            f"session:{user_id}:*",
            f"user_data:{user_id}"
        ]

        success = True
        for pattern in patterns:
            if ":" in pattern and "*" in pattern:
                # Delete keys matching pattern
                try:
                    keys = await self.redis_client.keys(pattern)
                    if keys:
                        await self.redis_client.delete(*keys)
                except Exception as e:
                    logger.error(f"Failed to delete keys for pattern {pattern}: {e}")
                    success = False
            else:
                # Delete specific key
                if not await self.delete(pattern):
                    success = False

        return success

    # Health check
    async def health_check(self) -> dict:
        """Comprehensive Redis health check"""
        try:
            if not self.redis_client:
                return {
                    "status": "unhealthy",
                    "error": "Redis client not initialized"
                }

            # Test basic operations
            test_key = "health_check_test"
            test_value = {"timestamp": "2024-01-01T00:00:00Z"}

            # Test set/get
            await self.set(test_key, test_value, 10)
            retrieved_value = await self.get(test_key)
            await self.delete(test_key)

            if retrieved_value != test_value:
                return {
                    "status": "unhealthy",
                    "error": "Redis set/get operation failed"
                }

            # Get Redis info
            info = await self.redis_client.info()

            return {
                "status": "healthy",
                "redis_version": info.get("redis_version"),
                "connected_clients": info.get("connected_clients"),
                "used_memory": info.get("used_memory_human"),
                "uptime": info.get("uptime_in_seconds"),
                "operations": {
                    "set": True,
                    "get": True,
                    "delete": True
                }
            }

        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }

    # Utilities
    async def get_stats(self) -> dict:
        """Get Redis statistics"""
        try:
            if not self.redis_client:
                return {"error": "Redis not connected"}

            info = await self.redis_client.info()

            return {
                "version": info.get("redis_version"),
                "connected_clients": info.get("connected_clients"),
                "used_memory": info.get("used_memory_human"),
                "total_commands_processed": info.get("total_commands_processed"),
                "keyspace_hits": info.get("keyspace_hits", 0),
                "keyspace_misses": info.get("keyspace_misses", 0),
                "uptime_in_seconds": info.get("uptime_in_seconds"),
                "hit_rate": (
                    info.get("keyspace_hits", 0) /
                    max(1, info.get("keyspace_hits", 0) + info.get("keyspace_misses", 0))
                ) * 100
            }

        except Exception as e:
            return {"error": str(e)}

    async def clear_cache(self, pattern: Optional[str] = None) -> int:
        """Clear cache keys"""
        try:
            if not self.redis_client:
                return 0

            if pattern:
                keys = await self.redis_client.keys(pattern)
                if keys:
                    return await self.redis_client.delete(*keys)
                return 0
            else:
                # Clear all keys (use with caution)
                return await self.redis_client.flushdb()

        except Exception as e:
            logger.error(f"Redis clear cache error: {e}")
            return 0

# Global Redis service instance
redis_service = RedisService()