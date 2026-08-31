import pytest

import tools.file_tool as file_tool


def test_resolved_safe_path_inside_project(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    resolved = file_tool._resolved_safe_path("hello.txt")

    assert resolved == tmp_path / "hello.txt"


def test_resolved_safe_path_blocks_parent_traversal(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    with pytest.raises(ValueError):
        file_tool._resolved_safe_path("../secret.txt")


def test_resolved_safe_path_blocks_absolute_path(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    outside = tmp_path.parent / "secret.txt"

    with pytest.raises(ValueError):
        file_tool._resolved_safe_path(str(outside))

def test_create_file(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    monkeypatch.setattr(
        "builtins.input",
        lambda _: "y",
    )

    result = file_tool.create_file("hello.txt", "Hello!")

    assert result["returncode"] == 0
    assert (tmp_path / "hello.txt").read_text() == "Hello!"


def test_create_file_rejected(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    monkeypatch.setattr(
        "builtins.input",
        lambda _: "n",
    )

    result = file_tool.create_file("hello.txt", "Hello!")

    assert result["returncode"] == 1
    assert "rejected" in result["stderr"]
    assert not (tmp_path / "hello.txt").exists()


def test_create_file_already_exists(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    (tmp_path / "hello.txt").write_text("old", encoding="utf-8")

    result = file_tool.create_file("hello.txt", "new")

    assert result["returncode"] == 1
    assert "already exists" in result["stderr"]


def test_read_file(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    test_file = tmp_path / "hello.txt"
    test_file.write_text("Hello world", encoding="utf-8")

    result = file_tool.read_file("hello.txt")

    assert result == {
        "stdout": "Hello world",
        "stderr": "",
        "returncode": 0,
    }


def test_read_file_does_not_exist(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    result = file_tool.read_file("missing.txt")

    assert result["returncode"] == 1
    assert "does not exist" in result["stderr"]


def test_read_file_directory(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    (tmp_path / "folder").mkdir()

    result = file_tool.read_file("folder")

    assert result["returncode"] == 1
    assert "is not a file" in result["stderr"]


def test_read_file_too_large(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(file_tool, "MAX_FILE_SIZE", 10)

    test_file = tmp_path / "large.txt"
    test_file.write_text("12345678901", encoding="utf-8")

    result = file_tool.read_file("large.txt")

    assert result["returncode"] == 1
    assert "exceeds max size" in result["stderr"]


def test_edit_file(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    test_file = tmp_path / "hello.txt"
    test_file.write_text("old content", encoding="utf-8")

    monkeypatch.setattr(
        "builtins.input",
        lambda _: "y",
    )

    result = file_tool.edit_file(
        "hello.txt",
        "new content",
    )

    assert result["returncode"] == 0
    assert test_file.read_text() == "new content"


def test_edit_file_rejected(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    test_file = tmp_path / "hello.txt"
    test_file.write_text("old content", encoding="utf-8")

    monkeypatch.setattr(
        "builtins.input",
        lambda _: "n",
    )

    result = file_tool.edit_file(
        "hello.txt",
        "new content",
    )

    assert result["returncode"] == 1
    assert "rejected" in result["stderr"]
    assert test_file.read_text() == "old content"


def test_edit_file_does_not_exist(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    result = file_tool.edit_file(
        "missing.txt",
        "new content",
    )

    assert result["returncode"] == 1
    assert "does not exist" in result["stderr"]


def test_edit_file_directory(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    (tmp_path / "folder").mkdir()

    result = file_tool.edit_file(
        "folder",
        "new content",
    )

    assert result["returncode"] == 1

def test_delete_file(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    test_file = tmp_path / "hello.txt"
    test_file.write_text("content", encoding="utf-8")

    monkeypatch.setattr(
        "builtins.input",
        lambda _: "y",
    )

    result = file_tool.delete_file("hello.txt")

    assert result["returncode"] == 0
    assert not test_file.exists()


def test_delete_file_rejected(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    test_file = tmp_path / "hello.txt"
    test_file.write_text("content", encoding="utf-8")

    monkeypatch.setattr(
        "builtins.input",
        lambda _: "n",
    )

    result = file_tool.delete_file("hello.txt")

    assert result["returncode"] == 1
    assert "cancelled" in result["stderr"]
    assert test_file.exists()


def test_delete_file_does_not_exist(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    result = file_tool.delete_file("missing.txt")

    assert result["returncode"] == 1
    assert "does not exist" in result["stderr"]


def test_delete_file_directory(monkeypatch, tmp_path):
    monkeypatch.setattr(file_tool, "PROJECT_ROOT", tmp_path)

    (tmp_path / "folder").mkdir()

    result = file_tool.delete_file("folder")

    assert result["returncode"] == 1
    assert "is not a file" in result["stderr"]
