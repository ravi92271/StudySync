# StudySync

StudySync is a student project for organizing course materials and generating study notes and practice quizzes from them. You add notes (as a file or pasted text), StudySync turns them into plain text, and a local AI model writes a summary, a study guide, and a multiple-choice quiz.

This repository contains a Next.js website (`frontend/`) and a Python FastAPI server (`backend/`). Both run on your own computer, and the AI runs locally through [Ollama](https://ollama.com), so your notes never leave your machine.

## Features

- **Add material two ways:** upload a file, or paste text straight into the app.
- **Supported files:** `.txt`, `.md`, `.pdf`, `.docx`, and `.pptx`.
- **PowerPoint support:** slide text, tables, and speaker notes are extracted, and pictures are described by a vision model so diagrams and screenshots end up in your notes too.
- **Classes and folders:** every document belongs to a class, and you can optionally sort documents into folders. Folders can be created, renamed, and deleted, and documents can be moved between them.
- **Delete documents** you no longer need.
- **Generated study materials:** a summary, a study guide, and a short quiz with explanations and a source excerpt from your notes for each question. Summaries and study guides are shown with formatting (bold text, headings, bullet lists, and tables).

## Before you start

Install these tools once on your computer:

1. **Git** to download the project: [git-scm.com/downloads](https://git-scm.com/downloads).
2. **Node.js** (version 20.9 or newer; choose the LTS release) for the website: [nodejs.org/en/download](https://nodejs.org/en/download). `npm` is installed with Node.js.
3. **uv** for the Python backend: [installation instructions](https://docs.astral.sh/uv/getting-started/installation/). You do not have to install Python separately: uv can download the Python version specified in `backend/.python-version`.
4. **Ollama** to run the AI models locally: [ollama.com/download](https://ollama.com/download).

A **terminal** is the app where you type the commands below (Terminal on macOS, or PowerShell on Windows). Open a new terminal after installing tools so it recognizes them. To check that installation worked, run each command separately:

```
git --version
node --version
npm --version
uv --version
ollama --version
```

If a command says it was not found, revisit that tool's installation instructions before continuing.

### Download the AI models

With Ollama installed and running, download the models once (each is several GB):

```
ollama pull llama3.2:3b
ollama pull gemma3:4b
```

| Model | Used for | Required? |
| ----- | -------- | --------- |
| `llama3.2:3b` | Summaries, study guides, and quizzes | Yes, to generate study materials |
| `gemma3:4b` | Describing images inside PowerPoint files | Optional. Without it, `.pptx` uploads still work but images are skipped |

To check that a model works, run `ollama run <model-name> "hello"`. Keep Ollama updated; older versions cannot load newer models.

**Choosing a different vision model.** Any Ollama model that accepts images works (for example `qwen2.5vl:3b`, `llava`, or `llama3.2-vision`). Pull it, then set the `STUDYSYNC_VISION_MODEL` environment variable before starting the backend:

```
# PowerShell, for the current terminal only
$env:STUDYSYNC_VISION_MODEL = "qwen2.5vl:3b"

# PowerShell, permanent (open a new terminal afterwards)
setx STUDYSYNC_VISION_MODEL "qwen2.5vl:3b"

# macOS / Linux
export STUDYSYNC_VISION_MODEL=qwen2.5vl:3b
```

Larger vision models (such as the 11B `llama3.2-vision`) need roughly 8 GB or more of free memory. The text model used for study materials is set in `backend/app/services/generation.py`.

## Get the code

If you already have the `StudySync` folder, open a terminal in that folder and skip the download command. Otherwise run:

```
git clone https://github.com/ravi92271/StudySync.git
cd StudySync
```

In the examples below, commands marked `backend/` or `frontend/` should be run **inside that folder**, not in the top-level `StudySync` folder. `cd` means "change directory."

## Start the backend (terminal 1)

From the `StudySync` folder:

```
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

`uv sync` installs the project's Python version and the dependencies listed in `pyproject.toml`, using `uv.lock`. The first run may take a while. `uv run` uses the project's local Python environment; you do not need to activate it manually. `--reload` restarts the server when backend code changes.

Leave this terminal open. Visit [http://127.0.0.1:8000/](http://127.0.0.1:8000/) to see `{"message":"Hello World"}`. Visit [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) for FastAPI's interactive API documentation.

The backend entry point is `backend/app/main.py`. The separate `backend/main.py` is a starter file and does not start the API.

## Start the frontend (terminal 2)

Open a **second** terminal, go to the `StudySync` folder, and run:

```
cd frontend
npm ci
npm run dev
```

`npm ci` installs the exact JavaScript dependencies recorded in `package-lock.json`. Leave this terminal open too. Visit [http://localhost:3000](http://localhost:3000) for the home page and [http://localhost:3000/workspace](http://localhost:3000/workspace) for the study workspace.

Keep both terminals running (plus Ollama in the background) while using the app. Press **Ctrl+C** in each terminal to stop its server.

If your backend runs somewhere other than `http://127.0.0.1:8000`, set `NEXT_PUBLIC_API_URL` before starting the frontend.

## Using the app

1. Open the **workspace** page.
2. **Add material:** enter a class name, then either choose **Upload file** or **Paste text**. Optionally pick a folder. Uploading a PowerPoint with many images can take a minute while the images are described.
3. **Organize:** create folders from the Documents panel. Use the **Folder** menu above a document to move it, and the Rename and Delete buttons next to a folder to manage it. Deleting a folder does **not** delete its documents; they move to "Unfiled."
4. **Generate:** open a document and click **Generate study materials**, then browse the Summary, Study guide, and Quiz tabs. Use **Regenerate materials** for a fresh version.
5. **Delete:** click **Delete document** to permanently remove a document and its generated materials. You will be asked to confirm.

Only the extracted text is stored. The original uploaded file is not kept.

## API overview

All routes are documented interactively at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

| Method and path | Purpose |
| --------------- | ------- |
| `GET /documents` | List all documents |
| `GET /documents/{id}` | Get one document |
| `POST /documents` | Upload a file (form fields: `file`, `class_name`, optional `folder_id`) |
| `POST /documents/text` | Save pasted text (JSON: `text`, `class_name`, optional `title`, `folder_id`) |
| `PATCH /documents/{id}` | Move a document to a folder (`folder_id`), or out of one with `null` |
| `DELETE /documents/{id}` | Delete a document |
| `POST /documents/{id}/generate` | Generate the summary, study guide, and quiz |
| `GET /folders` | List folders |
| `POST /folders` | Create a folder (JSON: `name`) |
| `PATCH /folders/{id}` | Rename a folder |
| `DELETE /folders/{id}` | Delete a folder (its documents become unfiled) |

## Where things go

| Location | Purpose |
| -------- | ------- |
| `frontend/app/page.tsx` | Website home page |
| `frontend/app/workspace/page.tsx` | Study workspace (upload, folders, notes, quiz) |
| `frontend/app/components/Markdown.tsx` | Renders the summary and study guide with formatting |
| `frontend/app/layout.tsx` | Shared page layout and metadata |
| `backend/app/main.py` | FastAPI application setup |
| `backend/app/routers/documents.py` | Document upload, move, delete, and generation routes |
| `backend/app/routers/folders.py` | Folder routes |
| `backend/app/db.py` | SQLite connection and table setup |
| `backend/app/models/` | Database table definitions and API response models |
| `backend/app/services/extraction.py` | PowerPoint reading and image description |
| `backend/app/services/generation.py` | AI prompt for summaries, study guides, and quizzes |
| `backend/app/data/` | Local SQLite database, created automatically (not committed) |
| `backend/pyproject.toml` / `backend/uv.lock` | Python dependency list and locked versions |
| `frontend/package.json` / `frontend/package-lock.json` | JavaScript dependency list and locked versions |

When adding a Python package, run `uv add <package-name>` **inside `backend/`**; for a frontend package, run `npm install <package-name>` **inside `frontend/`**. Commit changes to the relevant dependency file **and** lockfile so teammates install the same packages. Do not commit `backend/.venv/`, `frontend/node_modules/`, or `backend/app/data/`.

## If something does not work

- **`uv`, `node`, `npm`, or `ollama` is not recognized:** Install the missing tool from the links above, then open a new terminal.
- **`npm ci` fails with a Node version error:** Update Node.js to a supported version (20.9 or newer).
- **`Address already in use` / a port is busy:** Stop the other server using that port with Ctrl+C, then rerun the command.
- **"Cannot reach the API" on the website:** The backend is not running. Start it (see above) and reload the page.
- **Generating study materials fails or "connection refused":** Ollama is not running, or `llama3.2:3b` is not downloaded. Start Ollama and run `ollama pull llama3.2:3b`.
- **`404 Not Found` on a new route such as `/folders`, or new fields missing from responses:** The backend is running old code. Check that `backend/app/main.py` and `backend/app/models/document.py` are up to date, then stop the backend with Ctrl+C and start it again.
- **The study guide shows `**` asterisks instead of bold text:** Install the Markdown packages with `npm install` inside `frontend/` and restart `npm run dev`.
- **`.ppt` files are rejected:** Only the newer `.pptx` format is supported. Open the file in PowerPoint and save it as `.pptx`.
- **PowerShell says running scripts is disabled:** Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then open a new window.
- **Changes are not appearing:** Check that the corresponding terminal is still running and that you are editing files in the correct folder.