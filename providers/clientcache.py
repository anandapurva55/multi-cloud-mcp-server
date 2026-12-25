"""Reuse cloud SDK clients and credentials across tool calls.

Building a fresh client on every call means a new TLS connection on the first request, and on
GCP a new OAuth token: measured at roughly 600ms extra per call for each provider. Clients are
kept per environment and service instead. boto3 clients and Google client libraries are safe to
share between threads; creation is serialised by the lock below.
"""
import threading

_cache = {}
_lock = threading.RLock()


def cached(key, factory):
    """Return the object stored under `key`, creating it with `factory()` the first time."""
    with _lock:
        if key not in _cache:
            _cache[key] = factory()
        return _cache[key]


def clear():
    """Forget every cached client and credential (used by tests)."""
    with _lock:
        _cache.clear()
