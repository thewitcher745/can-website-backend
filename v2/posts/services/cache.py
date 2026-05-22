from functools import wraps
from typing import Callable, ParamSpec, TypeVar

from app_prepare import cache

P = ParamSpec("P")
T = TypeVar("T")


class CacheManager:
    @staticmethod
    def cached(
        key_prefix: str, ttl: int = 10800
    ) -> Callable[[Callable[P, T]], Callable[P, T]]:
        """
        Caches the results of a function as a decorator. Sets the cache key to the key prefix
        plus the args and kwargs of the function.
        """

        def decorator(func: Callable[P, T]) -> Callable[P, T]:
            @wraps(func)
            def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
                cache_key = f"{key_prefix}:{args}:{kwargs}"

                result = cache.cache.get(cache_key)

                # Return cached result if available
                if result is not None:
                    return result

                result = func(*args, **kwargs)
                cache.cache.set(cache_key, result, timeout=ttl)
                return result

            return wrapper

        return decorator

    @staticmethod
    def invalidate_prefix(prefix: str) -> None:
        """Delete all keys starting with prefix."""
        cache_keys = cache.cache._cache.keys()  # pyright: ignore[reportPrivateUsage]

        keys_to_delete = [key for key in cache_keys if key.startswith(prefix)]
        for key in keys_to_delete:
            cache.cache.delete(key)
