from io import BytesIO
from pathlib import Path
import sqlite3
from typing import cast
from zipfile import BadZipFile

import fitz
from docx import Document
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.models.document import CREATE_DOCUMENTS_TABLE, DocumentResponse

router = APIRouter(prefix="/documents", tags=["documents"])
DB_ROUTE = Path(__file__).resolve().parents[1] / "data" / "studysync.db"

def connect():
    DB_ROUTE.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_ROUTE)
    conn.row_factory = sqlite3.Row

    # Create the table here instead (if needed)
    conn.execute(CREATE_DOCUMENTS_TABLE)
    conn.commit()
    return conn

@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int):
    conn = connect()
    try:
        doc = conn.execute("""
            SELECT * FROM documents d
            WHERE d.id == ?;
            """, (document_id,)
            ).fetchone()
        if doc is None:
            raise HTTPException(status_code=404, detail="Document not found")
        return dict(doc)
    finally:
        conn.close()

@router.get("", response_model=list[DocumentResponse])
def get_documents():
    conn = connect()
    try:
        docs = conn.execute("""
            SELECT * FROM documents;
        """).fetchall()
        return [dict(doc) for doc in docs]
    finally:
        conn.close()

@router.post("", response_model=DocumentResponse, status_code=201)
async def upload_document(file: UploadFile = File(...), class_name: str = Form(...)):
    filename = file.filename or ""
    if not class_name.strip():
        raise HTTPException(status_code=400, detail="Class name cannot be empty")

    suffix = Path(filename).suffix.lower()
    if suffix not in {".txt", ".md", ".pdf", ".docx"}: # Add pptx / ppt later
        raise HTTPException(status_code=400, detail="Unsupported file type")

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="File is empty")

    try:
        if suffix in {".txt", ".md"}:
            text = data.decode("utf-8")
        elif suffix == ".pdf":
            with fitz.open(stream=data, filetype="pdf") as pages:
                text = "\n\n".join(cast(str, page.get_text("text")) for page in pages)
        else:
            doc = Document(BytesIO(data))
            text = "\n\n".join(p.text for p in doc.paragraphs)
    except (UnicodeDecodeError, fitz.FileDataError, ValueError, OSError, RuntimeError, BadZipFile) as exc:
        raise HTTPException(status_code=400, detail="Could not read this file") from exc

    if not text.strip():
        raise HTTPException(status_code=400, detail="No readable text found in file")

    conn = connect()
    try:
        cursor = conn.execute(
            "INSERT INTO documents (filename, class_name, markdown) VALUES (?, ?, ?)",
            (filename, class_name.strip(), text.strip()),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM documents WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        return dict(row)
    finally:
        conn.close()
