
"""File operations and Git version control for notes."""

import logging
import subprocess
from pathlib import Path


class NoteServiceError(Exception):
    """Raised when a note operation fails."""


class NoteService:
    """Manage notes and automatically maintain Git snapshots."""

    def __init__(self, author_name: str, author_email: str) -> None:
        self.author_name = author_name
        self.author_email = author_email
        self.logger = logging.getLogger(self.__class__.__name__)

    def list_directory(self, directory: Path) -> dict:
        """List folders and files inside a directory."""
        directory = directory.expanduser().resolve()

        if not directory.is_dir():
            raise NoteServiceError(
                f"Not a valid directory: {directory}"
            )

        try:
            entries = []

            for item in sorted(
                directory.iterdir(),
                key=lambda path: (
                    not path.is_dir(),
                    path.name.lower(),
                ),
            ):
                entries.append({
                    "name": item.name,
                    "path": str(item),
                    "is_dir": item.is_dir(),
                })

            return {
                "path": str(directory),
                "parent": str(directory.parent),
                "entries": entries,
            }

        except OSError as exc:
            self.logger.exception(
                "Unable to list directory: %s", directory
            )
            raise NoteServiceError(
                f"Cannot read directory: {exc}"
            ) from exc

    def read_file(self, path: Path) -> dict:
        """Read an existing UTF-8 text file."""
        path = path.expanduser().resolve()

        if not path.exists():
            raise NoteServiceError(
                f"File does not exist: {path}"
            )

        if not path.is_file():
            raise NoteServiceError(
                f"Path is not a file: {path}"
            )

        try:
            content = path.read_text(encoding="utf-8")

            return {
                "path": str(path),
                "content": content,
            }

        except (OSError, UnicodeError) as exc:
            self.logger.exception(
                "Unable to read file: %s", path
            )
            raise NoteServiceError(
                f"Cannot read file: {exc}"
            ) from exc

    def save_and_commit(self, path: Path, content: str) -> dict:
        """Save a note and commit its changes to Git."""
        if not isinstance(content, str):
            raise NoteServiceError(
                "Note content must be text"
            )

        path = path.expanduser().resolve()

        if not path.name or path.is_dir():
            raise NoteServiceError(
                "Choose a valid file path"
            )

        try:
            path.parent.mkdir(parents=True, exist_ok=True)

            # Avoid unnecessary writes and Git commits.
            if path.exists():
                if not path.is_file():
                    raise NoteServiceError(
                        "The selected path is not a file"
                    )

                current_content = path.read_text(
                    encoding="utf-8"
                )

                if current_content == content:
                    self._ensure_repository(path.parent)

                    relative_path = path.name
                    self._git(
                        path.parent,
                        "add",
                        "--",
                        relative_path,
                    )

                    staged = self._git(
                        path.parent,
                        "diff",
                        "--cached",
                        "--quiet",
                        "--",
                        relative_path,
                        check=False,
                    )

                    if staged.returncode == 0:
                        commit = self._git(
                            path.parent,
                            "rev-parse",
                            "--short",
                            "HEAD",
                        ).stdout.strip()

                        return {
                            "path": str(path),
                            "commit": commit,
                            "message": "No changes to save",
                            "unchanged": True,
                        }

            path.write_text(content, encoding="utf-8")

            self._ensure_repository(path.parent)

            relative_path = path.name

            # Stage only the selected note.
            self._git(
                path.parent,
                "add",
                "--",
                relative_path,
            )

            # Commit only this note, not unrelated staged files.
            self._git(
                path.parent,
                "-c",
                f"user.name={self.author_name}",
                "-c",
                f"user.email={self.author_email}",
                "commit",
                "--only",
                "-m",
                f"Update {path.name}",
                "--",
                relative_path,
            )

            commit = self._git(
                path.parent,
                "rev-parse",
                "--short",
                "HEAD",
            ).stdout.strip()

            self.logger.info(
                "Saved note %s with Git commit %s",
                path,
                commit,
            )

            return {
                "path": str(path),
                "commit": commit,
                "message": f"Saved version {commit}",
                "unchanged": False,
            }

        except NoteServiceError:
            raise

        except (OSError, UnicodeError, subprocess.SubprocessError) as exc:
            self.logger.exception(
                "Failed to save note: %s", path
            )

            if isinstance(exc, subprocess.CalledProcessError):
                details = exc.stderr or str(exc)
            else:
                details = str(exc)

            raise NoteServiceError(
                f"Could not save Git snapshot: {details}"
            ) from exc

    def _ensure_repository(self, directory: Path) -> None:
        """Use an existing Git repository or initialize one."""
        result = self._git(
            directory,
            "rev-parse",
            "--show-toplevel",
            check=False,
        )

        if result.returncode != 0:
            self._git(directory, "init")
            self.logger.info(
                "Initialized Git repository in %s",
                directory,
            )

    @staticmethod
    def _git(
        directory: Path,
        *args: str,
        check: bool = True,
    ) -> subprocess.CompletedProcess:
        """Execute a Git command safely."""
        return subprocess.run(
            ["git", *args],
            cwd=directory,
            check=check,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
