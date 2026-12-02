# Notepad Tracker

A lightweight, browser-based notepad application built with Flask and Python. It allows users to browse local directories, create and edit text files, and automatically save changes with Git version control.

Every meaningful save is recorded as a Git commit, providing a simple version history for your notes.

## Features

- **File Explorer:** Browse directories and view files and folders from the browser.
- **Create Notes:** Create new text files in your selected directory.
- **Edit Notes:** Open and edit existing text files.
- **Automatic Saving:** Changes are automatically saved after a short period of inactivity.
- **Git Version Control:** Each meaningful save is recorded as a Git commit.
- **Version History:** Use Git to review previous versions of your notes.
- **No Duplicate Commits:** Unchanged content does not generate unnecessary commits.
- **Custom File Locations:** Work with files in different local directories.
- **Logging and Error Handling:** Application errors are logged and handled through clear API responses.
- **Configuration:** Application settings can be customized using environment variables.
- **Automated Testing:** Unit tests and Flask API tests are included.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application and REST API |
| HTML5 | Application structure |
| CSS3 | User interface styling |
| JavaScript | Frontend interactions and auto-save |
| Git | Note version control |
| Pytest | Automated testing |

## Project Structure

```text
notepad-tracker/
│
├── app.py                  # Flask application and API routes
├── config.py               # Application configuration
├── notepad.py              # File operations and Git integration
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── .gitignore              # Files excluded from version control
│
├── static/
│   ├── app.js              # Frontend logic and auto-save
│   └── style.css           # Application styling
│
├── templates/
│   └── index.html          # Main application interface
│
└── tests/
    └── test_notepad.py     # Automated unit and API tests
```

## Prerequisites

Before running the application, make sure you have installed:

- Python 3.10 or later
- Git
- pip (Python package installer)

Check your installations:

```powershell
python --version
git --version
```

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/YOUR_USERNAME/notepad-tracker.git
```

### 2. Navigate to the project directory

```powershell
cd notepad-tracker
```

### 3. Create a virtual environment

```powershell
python -m venv venv
```

### 4. Activate the virtual environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

For Linux or macOS:

```bash
source venv/bin/activate
```

### 5. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## Running the Application

Start the Flask development server:

```powershell
python app.py
```

Open your browser and navigate to:

```text
http://127.0.0.1:5000
```

The Notepad Tracker interface will be available locally.

To stop the server, press `Ctrl + C` in the terminal.

**Security note:** The application is intended for local use. Keep it bound to `127.0.0.1` and do not expose it to an untrusted network because it can access local files.

## How It Works

### 1. Directory Browsing

The application allows users to navigate through local directories and view their contents using the file explorer.

### 2. Creating and Editing Notes

Users can create a new text file or select an existing file. The selected file's contents are loaded into the editor.

### 3. Automatic Saving

When the user modifies a note, the frontend waits briefly after typing stops before sending the updated content to the Flask backend.

This reduces unnecessary API requests while providing automatic saving.

### 4. Git Version Control

The backend uses Python's `subprocess` module to execute Git commands.

When a note is saved:

1. The target directory is checked for an existing Git repository.
2. A Git repository is initialized if necessary.
3. The updated file is staged.
4. A Git commit is created with a descriptive commit message.
5. The short commit ID is returned to the frontend.

If the content has not changed, an unnecessary commit is avoided.

Example commit history:

```text
a12bc34 Update journal.txt
b45de67 Update journal.txt
c78ef90 Update journal.txt
```

Each commit represents a different saved version of the note.

## Configuration

Application settings are maintained in `config.py`.

The following environment variables can be used to customize the application:

| Variable | Description | Default |
|---|---|---|
| `NOTEPAD_HOST` | Server host | `127.0.0.1` |
| `NOTEPAD_PORT` | Server port | `5000` |
| `NOTEPAD_DEBUG` | Enable debug mode | `false` |
| `NOTEPAD_LOG_LEVEL` | Logging level | `INFO` |
| `NOTEPAD_SECRET_KEY` | Flask secret key | Development key |
| `NOTEPAD_GIT_AUTHOR_NAME` | Git commit author | `Notepad Tracker` |
| `NOTEPAD_GIT_AUTHOR_EMAIL` | Git commit email | `notepad@localhost` |

Example configuration in Windows PowerShell:

```powershell
$env:NOTEPAD_PORT = "5000"
$env:NOTEPAD_LOG_LEVEL = "DEBUG"
$env:NOTEPAD_GIT_AUTHOR_NAME = "Your Name"
$env:NOTEPAD_GIT_AUTHOR_EMAIL = "your@email.com"

python app.py
```

## API Endpoints

The Flask backend exposes the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Loads the main application |
| GET | `/api/list` | Lists files and folders in a directory |
| GET | `/api/read` | Reads the contents of a selected file |
| POST | `/api/save` | Saves a file and creates a Git commit |

### Example: List Directory

```http
GET /api/list?path=C:\Users\YourName
```

### Example: Read a Note

```http
GET /api/read?path=C:\Users\YourName\journal.txt
```

### Example: Save a Note

```http
POST /api/save
Content-Type: application/json
```

Request body:

```json
{
    "path": "C:\\Users\\YourName\\journal.txt",
    "content": "My first note"
}
```

The API returns the saved file path and Git commit information.

## Running Automated Tests

The project uses Pytest for automated testing.

Run all tests:

```powershell
python -m pytest -v
```

If your Windows home directory already contains a Git repository, run tests with an isolated temporary directory:

```powershell
python -m pytest -v --basetemp "$env:WINDIR\Temp\notepad-tracker-tests"
```

The test suite covers:

- File creation and Git commit generation.
- Creation of new snapshots when content changes.
- Reading file contents.
- Handling missing files.
- Directory listing.
- Flask home-page response.
- Flask save API functionality.

## Error Handling and Logging

The application includes:

- Custom `NoteServiceError` exceptions for file and Git-related failures.
- Exception handling for filesystem and subprocess operations.
- Flask API error responses.
- Configurable application logging.
- A maximum request body size of 2 MB.

## Future Improvements

Possible enhancements include:

- Search and filter notes.
- Restore previous versions directly from the interface.
- Syntax highlighting for different file types.
- Dark mode.
- Better handling of simultaneous edits.
- More comprehensive API and frontend tests.

*Notepad Tracker is a local file-editing application designed to combine simple note-taking with automatic Git-based version history.*