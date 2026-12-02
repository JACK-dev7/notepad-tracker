
"""Flask application for a local Git-backed notepad."""

import logging
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from config import Config
from notepad import NoteService, NoteServiceError


def create_app(config_object=Config):
    """Create and configure the Flask application."""
    app = Flask(__name__)

    app.config.from_object(config_object)

    config_object.validate()

    logging.basicConfig(
        level=app.config["LOG_LEVEL"],
        format=(
            "%(asctime)s %(levelname)s "
            "%(name)s: %(message)s"
        ),
    )

    app.logger.setLevel(app.config["LOG_LEVEL"])

    logger = logging.getLogger(__name__)

    service = NoteService(
        author_name=app.config["GIT_AUTHOR_NAME"],
        author_email=app.config["GIT_AUTHOR_EMAIL"],
    )

    app.extensions["note_service"] = service

    @app.get("/")
    def index():
        """Display the notepad application."""
        return render_template("index.html")

    @app.get("/api/list")
    def list_directory():
        """List files and folders at the requested location."""
        try:
            requested_path = request.args.get("path")

            directory = (
                Path(requested_path).expanduser()
                if requested_path
                else Path.home()
            )

            result = service.list_directory(directory)
            return jsonify(result), 200

        except (NoteServiceError, OSError, ValueError) as exc:
            logger.warning("Directory listing failed: %s", exc)
            return jsonify(error=str(exc)), 400

    @app.get("/api/read")
    def read_note():
        """Read the contents of a selected note."""
        try:
            requested_path = request.args.get("path")

            if not requested_path:
                return jsonify(error="File path is required"), 400

            result = service.read_file(
                Path(requested_path).expanduser()
            )

            return jsonify(result), 200

        except (NoteServiceError, OSError, ValueError) as exc:
            logger.warning("Reading note failed: %s", exc)
            return jsonify(error=str(exc)), 400

    @app.post("/api/save")
    def save_note():
        """Save note content and create a Git snapshot."""
        try:
            if not request.is_json:
                return jsonify(
                    error="Request must contain JSON data"
                ), 415

            data = request.get_json(silent=True)

            if not isinstance(data, dict):
                return jsonify(
                    error="Invalid JSON request body"
                ), 400

            file_path = data.get("path")
            content = data.get("content")

            if not isinstance(file_path, str) or not file_path.strip():
                return jsonify(
                    error="A valid file path is required"
                ), 400

            if not isinstance(content, str):
                return jsonify(
                    error="Note content must be text"
                ), 400

            result = service.save_and_commit(
                Path(file_path).expanduser(),
                content,
            )

            return jsonify(result), 200

        except (NoteServiceError, OSError, ValueError) as exc:
            logger.warning("Saving note failed: %s", exc)
            return jsonify(error=str(exc)), 400

    @app.errorhandler(413)
    def request_too_large(error):
        """Handle requests exceeding the configured size limit."""
        return jsonify(
            error="Note is too large. Maximum request size is 2 MB."
        ), 413

    return app


if __name__ == "__main__":
    application = create_app()

    application.run(
        host=application.config["HOST"],
        port=application.config["PORT"],
        debug=application.config["DEBUG"],
    )
