# StudySync frontend

Run `npm ci` and `npm run dev` in this directory, then visit http://localhost:3000/workspace. The API defaults to http://127.0.0.1:8000. To use another URL, set `NEXT_PUBLIC_API_URL` in `frontend/.env.local` and restart the frontend. The backend allows the origins http://localhost:3000 and http://127.0.0.1:3000; if Next.js uses another port, add its origin in `backend/app/main.py`. See the [root README](../README.md) for Ollama setup and a complete walkthrough.

## API contract for the workspace

- `GET /documents` returns an array of documents.
- `POST /documents` accepts `multipart/form-data` fields `file` (TXT, MD, PDF, DOCX, or PPTX), `class_name` (string), and optional `folder_id` (integer); returns the created document. `POST /documents/text` accepts JSON with `text`, `class_name`, optional `title`, and optional `folder_id`.
- A document has `{ "id": 1, "filename": "lecture.pdf", "class_name": "CS410", "markdown": "Extracted notes", "folder_id": null, "materials": null }` (plus `uploaded_at`). After generation, `GET /documents` includes saved materials.
- `POST /documents/{id}/generate` returns `{ "summary": "...", "study_guide": "...", "quiz": [...] }` and saves this result on the document. Each quiz item has `question` (string), `choices` (string array), `correct_index` (zero-based integer), `explanation` (string), and `source_excerpt` (string).
- API errors should return JSON with a string `detail` and an appropriate HTTP error status.
- `GET /folders`, `POST /folders`, `PATCH /folders/{id}`, and `DELETE /folders/{id}` manage folders. `PATCH /documents/{id}` moves a document; `DELETE /documents/{id}` removes it.

Run `npm run lint` and `npm run build` to check the frontend. The landing page is at `/`; the functional workspace is at `/workspace`.
