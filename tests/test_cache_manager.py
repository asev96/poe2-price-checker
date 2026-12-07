
import pytest

from core.cache_manager import CacheManager


@pytest.fixture
def cache(tmp_path):

    return CacheManager(
        cache_dir=tmp_path,
        ttl=3600
    )


def test_save_and_load(cache):

    data = {"name": "Divine Orb", "price": 100}

    cache.save("test", data)

    assert cache.load("test") == data


def test_missing_cache(cache):

    assert cache.load("missing") is None


def test_expired_cache(tmp_path):

    cache = CacheManager(
        cache_dir=tmp_path,
        ttl=0
    )

    cache.save("test", {"price": 100})

    assert cache.load("test") is None


def test_allow_expired_cache(tmp_path):

    cache = CacheManager(
        cache_dir=tmp_path,
        ttl=0
    )

    data = {"price": 100}

    cache.save("test", data)

    assert cache.load(
        "test",
        allow_expired=True
    ) == data


def test_delete_cache(cache):

    cache.save("test", {"price": 100})

    cache.delete("test")

    assert cache.load("test") is None


def test_clear_cache(cache):

    cache.save("item1", {"price": 100})
    cache.save("item2", {"price": 200})

    cache.clear()

    assert cache.load("item1") is None
    assert cache.load("item2") is None


def test_corrupted_cache(cache):

    path = cache.get_cache_path("test")

    path.write_text("invalid JSON")

    assert cache.load("test") is None


def test_separate_cache_keys(cache):

    cache.save("Standard:Currency", {"price": 100})
    cache.save("Standard:Essences", {"price": 200})

    assert cache.load("Standard:Currency") == {
        "price": 100
    }

    assert cache.load("Standard:Essences") == {
        "price": 200
    }
