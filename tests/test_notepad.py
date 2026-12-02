"""Unit tests for note storage and version history."""

import subprocess

import pytest

from app import create_app
from notepad import NoteService, NoteServiceError


@pytest.fixture
def service():
    return NoteService("Test Author", "test@example.com")


def test_save_creates_file_and_git_commit(service, tmp_path):
    note = tmp_path / "journal.txt"

    result = service.save_and_commit(note, "first draft")

    assert note.read_text(encoding="utf-8") == "first draft"
    assert result["commit"]
    history = subprocess.run(
        ["git", "log", "-1", "--format=%s"], cwd=tmp_path,
        check=True, capture_output=True, text=True,
    )
    assert history.stdout.strip() == "Update journal.txt"


def test_each_save_creates_a_new_snapshot(service, tmp_path):
    note = tmp_path / "journal.txt"

    # Initialize an isolated Git repository for this test.
    subprocess.run(
        ["git", "init"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    )

    service.save_and_commit(note, "first")
    result = service.save_and_commit(note, "second")

    count = subprocess.run(
        ["git", "rev-list", "--count", "HEAD"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    )

    assert note.read_text(encoding="utf-8") == "second"
    assert count.stdout.strip() == "2"
    assert result["commit"]


def test_read_file_returns_note_contents(service, tmp_path):
    note = tmp_path / "draft.txt"
    note.write_text("hello", encoding="utf-8")

    assert service.read_file(note)["content"] == "hello"


def test_read_missing_file_raises_clear_error(service, tmp_path):
    with pytest.raises(NoteServiceError, match="File does not exist"):
        service.read_file(tmp_path / "missing.txt")


def test_list_directory_separates_entries(service, tmp_path):
    (tmp_path / "folder").mkdir()
    (tmp_path / "note.txt").write_text("", encoding="utf-8")

    result = service.list_directory(tmp_path)

    assert [entry["is_dir"] for entry in result["entries"]] == [True, False]


def test_home_page_loads(tmp_path):
    class TestConfig:
        TESTING = True
        LOG_LEVEL = "INFO"
        GIT_AUTHOR_NAME = "Test Author"
        GIT_AUTHOR_EMAIL = "test@example.com"

        @classmethod
        def validate(cls):
            pass

    app = create_app(TestConfig)
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"Notepad" in response.data


def test_save_api_creates_note(tmp_path):
    class TestConfig:
        TESTING = True
        LOG_LEVEL = "INFO"
        GIT_AUTHOR_NAME = "Test Author"
        GIT_AUTHOR_EMAIL = "test@example.com"

        @classmethod
        def validate(cls):
            pass

    app = create_app(TestConfig)
    client = app.test_client()

    note_path = tmp_path / "api-note.txt"

    response = client.post(
        "/api/save",
        json={
            "path": str(note_path),
            "content": "Created through API",
        },
    )

    assert response.status_code == 200
    assert note_path.read_text(encoding="utf-8") == "Created through API"
    assert response.get_json()["commit"]

