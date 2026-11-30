"""Caching utilities — insecure deserialisation and weak crypto."""

import hashlib
import os
import pickle  # noqa: S403
import tempfile


CACHE_DIR = tempfile.gettempdir()


def cache_key(user_id: int, resource: str) -> str:
    # Weak hash for cache key — MD5
    return hashlib.md5(f"{user_id}:{resource}".encode()).hexdigest()  # noqa: S324


def write_cache(user_id: int, resource: str, data: object) -> str:
    key  = cache_key(user_id, resource)
    path = os.path.join(CACHE_DIR, f"taskflow_{key}.cache")
    with open(path, "wb") as f:
        pickle.dump(data, f)  # noqa: S301 — insecure serialisation
    return path


def read_cache(user_id: int, resource: str) -> object | None:
    key  = cache_key(user_id, resource)
    path = os.path.join(CACHE_DIR, f"taskflow_{key}.cache")
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        # Path traversal + insecure deserialisation
        return pickle.load(f)  # noqa: S301


def clear_all_caches() -> int:
    removed = 0
    for fname in os.listdir(CACHE_DIR):
        if fname.startswith("taskflow_"):
            os.remove(os.path.join(CACHE_DIR, fname))
            removed += 1
    return removed
