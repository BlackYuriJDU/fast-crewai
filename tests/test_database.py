"""Tests for the Python fallback of AcceleratedSQLiteWrapper."""

from fast_crewai.database import AcceleratedSQLiteWrapper


def _db(tmp_path):
    db = AcceleratedSQLiteWrapper(str(tmp_path / "memories.db"), use_rust=False)
    db.save_memory("Raised prices by 50% in Q3", {}, "2026-01-01T00:00:00", 1.0)
    db.save_memory("Raised prices by 50 dollars", {}, "2026-01-02T00:00:00", 1.0)
    db.save_memory("Renamed user_id column", {}, "2026-01-03T00:00:00", 1.0)
    db.save_memory("Renamed userXid column", {}, "2026-01-04T00:00:00", 1.0)
    db.save_memory(r"Escaped a\b path", {}, "2026-01-05T00:00:00", 1.0)
    return db


def _descriptions(results):
    return sorted(row["task_description"] for row in results)


def test_python_search_treats_percent_literally(tmp_path):
    results = _db(tmp_path)._python_search_memories("50%")
    assert _descriptions(results) == ["Raised prices by 50% in Q3"]


def test_python_search_treats_underscore_literally(tmp_path):
    results = _db(tmp_path)._python_search_memories("user_id")
    assert _descriptions(results) == ["Renamed user_id column"]


def test_python_search_treats_backslash_literally(tmp_path):
    results = _db(tmp_path)._python_search_memories(r"a\b")
    assert _descriptions(results) == [r"Escaped a\b path"]


def test_python_search_still_matches_substrings(tmp_path):
    results = _db(tmp_path)._python_search_memories("Raised prices")
    assert _descriptions(results) == [
        "Raised prices by 50 dollars",
        "Raised prices by 50% in Q3",
    ]
