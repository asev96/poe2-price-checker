import json
import time
import hashlib
from pathlib import Path
from turtle import title


class CacheManager:
    def __init__(self, cache_dir="cache", ttl=3600):
        self.cache_dir = Path(cache_dir)
        self.ttl = ttl

        self.cache_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def get_cache_path(self, key):
        filename = hashlib.sha256(
            key.encode()
        ).hexdigest()

        return self.cache_dir / f"{filename}.json"

    def save(self, key, data):
        path = self.get_cache_path(key)
        cache_data = {
            "timestamp": time.time(),
            "data": data
        }

        temporary_path = path.with_suffix(".tmp")
        with temporary_path.open(
            "w", encoding="utf-8"
        ) as file:
            json.dump(cache_data, file, indent=4)
        temporary_path.replace(path)

    def load(self, key, allow_expired=False):
        path = self.get_cache_path(key)

        if not path.exists():
            print(f"Cache file does not exist: {path}")
            return None

        try:
            with path.open(
                "r", encoding="utf-8"
            ) as file:
                cache_data = json.load(file)

            age = time.time() - cache_data["timestamp"]

            if age >= self.ttl and not allow_expired:
                return None
            return cache_data["data"]
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def delete(self, key):
        path = self.get_cache_path(key)
        path.unlink(missing_ok=True)

    def clear(self):
        for path in self.cache_dir.glob("*.json"):
            path.unlink()
