from collections import OrderedDict
import sys


class FIFOCache:
    def __init__(self, max_bytes: int = 64 * 1024 * 1024):
        self._cache = OrderedDict()
        self._size = 0
        self._max_bytes = max_bytes

    def _sizeof(self, obj) -> int:
        return sys.getsizeof(obj)

    def get(self, key):
        return self._cache.get(key)

    def set(self, key, value):
        entry_size = self._sizeof(key) + self._sizeof(value)
        self._cache[key] = value
        self._size += entry_size

        while self._size > self._max_bytes:
            old_key, old_val = self._cache.popitem(last=False)
            self._size -= self._sizeof(old_key) + self._sizeof(old_val)
