# StudySync frontend

Run `npm ci` and `npm run dev` in this directory, then visit http://localhost:3000/workspace. The API defaults to http://127.0.0.1:8000. To use another URL, set `NEXT_PUBLIC_API_URL` in `frontend/.env.local` and restart the frontend. The backend must allow the origin http://localhost:3000 for browser requests.

## API contract for the workspace

- `GET /documents` returns an array of documents.
- `POST /documents` accepts `multipart/form-data` fields `file` (TXT, MD, PDF, or DOCX) and `class_name` (string); returns the created document.
- A document has `{ "id": 1, "filename": "lecture.pdf", "class_name": "CS410", "markdown": "# Extracted notes", "materials": null }`. `materials` is optional until generation is implemented. On subsequent visits, `GET /documents` should include saved materials.
- `POST /documents/{id}/generate` returns `{ "summary": "...", "study_guide": "...", "quiz": [...] }` and saves this result on the document. Each quiz item has `question` (string), `choices` (string array), `correct_index` (zero-based integer), `explanation` (string), and `source_excerpt` (string).
- API errors should return JSON with a string `detail` and an appropriate HTTP error status.

Run `npm run lint` and `npm run build` to check the frontend. The landing page is at `/`; the functional workspace is at `/workspace`.
