
const locationInput = document.querySelector('#location');
const fileList = document.querySelector('#file-list');
const editor = document.querySelector('#editor');
const statusLabel = document.querySelector('#save-status');
const filenameLabel = document.querySelector('#current-file');
const commitInfo = document.querySelector('#commit-info');
const wordCount = document.querySelector('#word-count');

const dialog = document.querySelector('#new-file-dialog');
const filenameInput = document.querySelector('#filename');
const newFileForm = document.querySelector('#new-file-form');

let currentPath = '';
let saveTimer = null;
let saveQueue = Promise.resolve(true);
let dirty = false;

async function api(url, options = {}) {
    const response = await fetch(url, options);

    let result;

    try {
        result = await response.json();
    } catch {
        throw new Error(
            `Server returned an invalid response (${response.status}).`
        );
    }

    if (!response.ok) {
        throw new Error(result.error || 'Request failed');
    }

    return result;
}

function showStatus(message, state = '') {
    statusLabel.textContent = message;
    statusLabel.className = `status ${state}`;
}

function updateCount() {
    const content = editor.value.trim();
    const words = content ? content.split(/\s+/).length : 0;

    wordCount.textContent =
        `${words} ${words === 1 ? 'word' : 'words'}`;
}

function scheduleSave() {
    dirty = true;

    clearTimeout(saveTimer);

    showStatus('Typing…', 'saving');

    saveTimer = setTimeout(() => {
        save();
    }, 900);
}

async function save() {
    clearTimeout(saveTimer);

    if (!currentPath || !dirty) {
        return saveQueue;
    }

    const path = currentPath;
    const content = editor.value;

    dirty = false;

    const task = saveQueue.then(async () => {
        if (currentPath === path) {
            showStatus('Saving…', 'saving');
        }

        const data = await api('/api/save', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                path: path,
                content: content,
            }),
        });

        if (currentPath === path) {
            commitInfo.textContent = `Git snapshot · ${data.commit}`;

            if (editor.value === content && !dirty) {
                showStatus(
                    data.unchanged ? 'No changes to save' : 'Saved'
                );
            } else {
                dirty = true;
                scheduleSave();
            }
        }

        return true;
    }).catch(error => {
        if (currentPath === path) {
            dirty = true;
            showStatus(error.message, 'error');
        }

        return false;
    });

    saveQueue = task;

    return task;
}

async function flushPendingSave() {
    clearTimeout(saveTimer);

    if (dirty) {
        const success = await save();

        if (!success) {
            return false;
        }
    }

    const success = await saveQueue;

    if (!success) {
        return false;
    }

    if (dirty) {
        return flushPendingSave();
    }

    return true;
}

async function browse(path) {
    try {
        const data = await api(
            `/api/list?path=${encodeURIComponent(path)}`
        );

        locationInput.value = data.path;
        fileList.replaceChildren();

        document.querySelector('#up-folder').onclick = () => {
            browse(data.parent);
        };

        if (!data.entries.length) {
            const emptyMessage = document.createElement('p');
            emptyMessage.className = 'empty-state';
            emptyMessage.textContent = 'This folder is empty.';
            fileList.append(emptyMessage);
        }

        data.entries.forEach(entry => {
            const button = document.createElement('button');

            button.className = 'file-entry';

            if (entry.path === currentPath) {
                button.classList.add('selected');
            }

            const icon = document.createElement('span');
            icon.className = 'file-icon';
            icon.textContent = entry.is_dir ? '▰' : '▤';

            const name = document.createElement('span');
            name.textContent = entry.name;

            button.append(icon, name);
            button.title = entry.name;

            button.onclick = () => {
                if (entry.is_dir) {
                    browse(entry.path);
                } else {
                    openNote(entry.path);
                }
            };

            fileList.append(button);
        });
    } catch (error) {
        showStatus(error.message, 'error');
    }
}

async function openNote(path) {
    const saved = await flushPendingSave();

    if (!saved) {
        showStatus(
            'Could not save the previous note. Please retry.',
            'error'
        );
        return;
    }

    try {
        const data = await api(
            `/api/read?path=${encodeURIComponent(path)}`
        );

        currentPath = data.path;

        filenameLabel.textContent =
            path.split(/[\\/]/).pop();

        editor.value = data.content;
        editor.disabled = false;

        commitInfo.textContent = '';
        dirty = false;

        updateCount();
        showStatus('Ready');

        await browse(locationInput.value);
    } catch (error) {
        showStatus(error.message, 'error');
    }
}

function isValidFilename(name) {
    const invalidCharacters = /[<>:"/\\|?*\u0000-\u001F]/;

    const reservedNames =
        /^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?$/i;

    return (
        name.length > 0 &&
        name !== '.' &&
        name !== '..' &&
        !invalidCharacters.test(name) &&
        !/[. ]$/.test(name) &&
        !reservedNames.test(name)
    );
}

editor.addEventListener('input', () => {
    updateCount();
    scheduleSave();
});

document.querySelector('#go-location').onclick = () => {
    browse(locationInput.value);
};

locationInput.addEventListener('keydown', event => {
    if (event.key === 'Enter') {
        browse(locationInput.value);
    }
});

document.querySelector('#new-file').onclick = () => {
    filenameInput.value = 'note.txt';
    dialog.showModal();
};

newFileForm.addEventListener('submit', async event => {
    event.preventDefault();

    const name = filenameInput.value.trim();

    if (!isValidFilename(name)) {
        showStatus('Please enter a valid filename.', 'error');
        return;
    }

    const saved = await flushPendingSave();

    if (!saved) {
        showStatus(
            'Save the previous note before creating another.',
            'error'
        );
        return;
    }

    const directory = locationInput.value.replace(/[\\/]+$/, '');

    const newPath = `${directory}/${name}`;

    currentPath = newPath;
    filenameLabel.textContent = name;

    editor.value = '';
    editor.disabled = false;

    dirty = true;
    updateCount();

    dialog.close();

    await save();

    await browse(locationInput.value);

    editor.focus();
});

browse('');
