# StudySync

StudySync is a student project for organizing course materials and generating study notes and practice quizzes from them. You add notes (as a file or pasted text), StudySync turns them into plain text, and a local AI model writes a summary, a study guide, and a multiple-choice quiz.

This repository contains a Next.js website (`frontend/`) and a Python FastAPI server (`backend/`). Both run on your own computer, and the AI runs locally through [Ollama](https://ollama.com), so your notes never leave your machine.

## Features

- **Add material two ways:** upload a file, or paste text straight into the app.
- **Supported files:** `.txt`, `.md`, `.pdf`, `.docx`, and `.pptx`.
- **PowerPoint support:** slide text, tables, and speaker notes are extracted. With a compatible vision model installed and running, the app also attempts to describe pictures in the slides.
- **Class labels and folders:** enter a class name for each document, and optionally sort documents into folders. Folders can be created, renamed, and deleted, and documents can be moved between them.
- **Delete documents** you no longer need.
- **Generated study materials:** a summary, a study guide, and a short quiz with explanations and model-provided source excerpts. The workspace displays summaries and guides as plain text with line breaks.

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

To check the text model, run `ollama run llama3.2:3b "hello"`. Keep Ollama updated; older versions cannot load newer models.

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
2. **Add material:** enter a class name, then either choose **Upload file** or **Paste text**. Optionally pick a folder. Uploading a PowerPoint with many images can take longer if the optional vision model is installed; without it, image descriptions are skipped.
3. **Organize:** create folders from the Documents panel. Use the **Folder** menu above a document to move it, and the Rename and Delete buttons next to a folder to manage it. Deleting a folder does **not** delete its documents; they move to "Unfiled."
4. **Generate:** open a document and click **Generate study materials**, then browse the Summary, Study guide, and Quiz tabs. Use **Regenerate materials** for a fresh version.
5. **Delete:** click **Delete document** to permanently remove a document and its generated materials. You will be asked to confirm.

The app stores extracted text and generated materials in a local SQLite database. It does not retain the original uploaded file; if you need the original slides or document, keep your own copy.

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
| `backend/app/models/` | SQLite table definitions and Pydantic API response models |
| `backend/app/services/extraction.py` | PowerPoint reading and image description |
| `backend/app/services/generation.py` | AI prompt for summaries, study guides, and quizzes |
| `backend/app/data/` | Local SQLite database, created automatically (not committed) |
| `backend/pyproject.toml` / `backend/uv.lock` | Python dependency list and locked versions |
| `frontend/package.json` / `frontend/package-lock.json` | JavaScript dependency list and locked versions |

When adding a Python package, run `uv add <package-name>` **inside `backend/`**; for a frontend package, run `npm install <package-name>` **inside `frontend/`**. Commit changes to the relevant dependency file **and** lockfile so teammates install the same packages. Do not commit `backend/.venv/`, `frontend/node_modules/`, or `backend/app/data/`.

## How it works

For file uploads, `backend/app/routers/documents.py` checks the extension and extracts text: UTF-8 decoding for TXT/MD, PyMuPDF for text-based PDFs, `python-docx` for DOCX paragraphs, and `python-pptx` in `backend/app/services/extraction.py` for PPTX text, tables, and speaker notes. The optional vision model describes supported slide pictures. Pasted text enters through `POST /documents/text` (up to 200,000 characters). The extracted content goes into the `markdown` SQLite column. PDF and DOCX extraction produces readable plain text, not a full conversion of their layout into Markdown; PPTX extraction adds slide headings and simple table formatting.

`POST /documents/{id}/generate` loads the saved text and uses LangChain's `ChatOllama` client with `llama3.2:3b` and a structured Pydantic `Materials` response. It requests a summary, study guide, and quiz in one call, then validates the response structure, answer indexes, and nonempty source excerpts. Invalid model output is retried up to three times. The result is saved as JSON in the document's `materials_json` column; GET returns it under `materials`, allowing a page refresh to restore the study materials. SQLite initialization adds missing columns for existing local databases. Quiz scoring and display happen in `frontend/app/workspace/page.tsx`; a student's selected answers are held in page state rather than saved.

## Evaluating the generated content

To evaluate accuracy, upload a few representative course documents and compare each generated quiz question, indicated correct choice, explanation, and excerpt against the **original** material. Record the number of supported, incorrect, and unsupported questions for each document; also check the summary and guide for unsupported claims. Pydantic validation checks structure and bounds, but the app does not automatically determine whether an answer is factually correct or an excerpt truly supports it. Keep human review results separate from the app's technical checks.

## Current format limits

- `.ppt` and `.doc` are not accepted; save them as `.pptx` and `.docx`. Scanned/image-only PDFs have no OCR and may yield no readable text.
- PPTX image descriptions require an available compatible vision model; some formats or small images are skipped. TXT and MD files must decode as UTF-8.
- The app stores extracted text, not the original uploaded file. PDF and DOCX layout, diagrams, and some tables may not survive text extraction.

## If something does not work

- **`uv`, `node`, `npm`, or `ollama` is not recognized:** Install the missing tool from the links above, then open a new terminal.
- **`npm ci` fails with a Node version error:** Update Node.js to a supported version (20.9 or newer).
- **`Address already in use` / a port is busy:** Stop the other server using that port with Ctrl+C, then rerun the command.
- **"Cannot reach the API" on the website:** Confirm the backend responds at `http://127.0.0.1:8000/docs`, and check that the frontend is running at `http://localhost:3000` or `http://127.0.0.1:3000`. If Next.js chose another port, its origin must also be allowed in `backend/app/main.py`; restart the backend after editing it. Check `NEXT_PUBLIC_API_URL` if you changed the backend address.
- **Generating study materials fails or "connection refused":** Ollama is not running, or `llama3.2:3b` is not downloaded. Start Ollama and run `ollama pull llama3.2:3b`.
- **`404 Not Found` on a new route such as `/folders`, or new fields missing from responses:** The backend is running old code. Check that `backend/app/main.py` and `backend/app/models/document.py` are up to date, then stop the backend with Ctrl+C and start it again.
- **The study guide shows `**` asterisks instead of bold text:** The workspace displays generated text without rendering Markdown syntax. This is the current display behavior, not a missing package.
- **`.ppt` files are rejected:** Only the newer `.pptx` format is supported. Open the file in PowerPoint and save it as `.pptx`.
- **PowerShell says running scripts is disabled:** Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then open a new window.
- **Changes are not appearing:** Check that the corresponding terminal is still running and that you are editing files in the correct folder.