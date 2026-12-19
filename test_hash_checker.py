import hashlib
import json
import logging

import hash_checker


def test_hash_file(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Hello Python", encoding="utf-8")

    expected = hashlib.sha256(b"Hello Python").hexdigest()

    assert hash_checker.hash_file(file_path) == expected


def test_scan_includes_subfolders(tmp_path):
    subfolder = tmp_path / "subfolder"
    subfolder.mkdir()

    (subfolder / "sample.txt").write_text(
        "Test content",
        encoding="utf-8"
    )

    snapshot = hash_checker.scan_folder(tmp_path)

    assert "subfolder/sample.txt" in snapshot


def test_ignore_patterns(tmp_path):
    (tmp_path / "normal.txt").write_text("Keep", encoding="utf-8")
    (tmp_path / "temporary.tmp").write_text("Ignore", encoding="utf-8")

    git_folder = tmp_path / ".git"
    git_folder.mkdir()
    (git_folder / "data.txt").write_text("Ignore", encoding="utf-8")

    snapshot = hash_checker.scan_folder(
        tmp_path,
        ["*.tmp", ".git"]
    )

    assert "normal.txt" in snapshot
    assert "temporary.tmp" not in snapshot
    assert ".git/data.txt" not in snapshot


def test_added_file():
    old = {"file1.txt": "hash1"}
    new = {
        "file1.txt": "hash1",
        "file2.txt": "hash2"
    }

    result = hash_checker.compare_snapshots(old, new)

    assert result["added"] == ["file2.txt"]


def test_modified_file():
    old = {"file1.txt": "old_hash"}
    new = {"file1.txt": "new_hash"}

    result = hash_checker.compare_snapshots(old, new)

    assert result["modified"] == ["file1.txt"]


def test_deleted_file():
    old = {
        "file1.txt": "hash1",
        "file2.txt": "hash2"
    }
    new = {"file1.txt": "hash1"}

    result = hash_checker.compare_snapshots(old, new)

    assert result["deleted"] == ["file2.txt"]


def test_unchanged_file():
    old = {"file1.txt": "same_hash"}
    new = {"file1.txt": "same_hash"}

    result = hash_checker.compare_snapshots(old, new)

    assert result["unchanged"] == ["file1.txt"]


def test_permission_error_does_not_stop_scan(tmp_path, monkeypatch):
    good_file = tmp_path / "good.txt"
    bad_file = tmp_path / "restricted.txt"

    good_file.write_text("Accessible", encoding="utf-8")
    bad_file.write_text("Simulated permission error", encoding="utf-8")

    original_hash_file = hash_checker.hash_file

    def simulated_hash(file_path):
        if file_path.name == "restricted.txt":
            raise PermissionError("Access denied")

        return original_hash_file(file_path)

    monkeypatch.setattr(hash_checker, "hash_file", simulated_hash)

    errors = []

    snapshot = hash_checker.scan_folder(
        tmp_path,
        errors=errors
    )

    assert "good.txt" in snapshot
    assert "restricted.txt" not in snapshot
    assert "restricted.txt" in errors


def test_error_does_not_look_like_deletion():
    old = {"restricted.txt": "old_hash"}
    new = {}

    result = hash_checker.compare_snapshots(
        old,
        new,
        protected_paths={"restricted.txt"}
    )

    assert result["deleted"] == []


def test_baseline_save_and_load(tmp_path):
    baseline_path = tmp_path / "baseline.json"
    snapshot = {"sample.txt": "a" * 64}

    hash_checker.save_baseline(snapshot, baseline_path)

    loaded = hash_checker.load_baseline(baseline_path)

    assert loaded == snapshot


def test_logging_creates_timestamped_log(tmp_path):
    log_path = tmp_path / "filewatch.log"

    logger = hash_checker.setup_logging(log_path)
    logger.info("Test change detected")

    for handler in logger.handlers:
        handler.flush()

    content = log_path.read_text(encoding="utf-8")

    assert "INFO" in content
    assert "Test change detected" in content





