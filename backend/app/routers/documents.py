from io import BytesIO
from pathlib import Path
import sqlite3
from typing import cast
from zipfile import BadZipFile
from docx import Document
from fastapi import APIRouter, File, Form, HTTPException, Response, UploadFile
from fastapi.concurrency import run_in_threadpool
from pptx.exc import PackageNotFoundError
from pydantic import BaseModel
from app.db import connect
from app.models.document import DocumentResponse
from app.models.materials import Materials
from app.services.extraction import extract_pptx
from app.services.generation import generate_material
import fitz

router = APIRouter(prefix="/documents", tags=["documents"])
MAX_TEXT_CHARS = 200_000

def document_response(row: sqlite3.Row) -> dict:
    document = dict(row)
    document["materials"] = (
        Materials.model_validate_json(row["materials_json"])
        if row["materials_json"] else None
    )
    return document

@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int):
    # Finds a specific document
    conn = connect()
    try:
        doc = conn.execute("""
            SELECT * FROM documents d
            WHERE d.id == ?;
            """, (document_id,)
            ).fetchone()
        if doc is None:
            raise HTTPException(status_code=404, detail="Document not found")
        return document_response(doc)
    finally:
        conn.close()

@router.get("", response_model=list[DocumentResponse])
def get_documents():
    # Returns the full document list
    conn = connect()
    try:
        docs = conn.execute("""
            SELECT * FROM documents;
        """).fetchall()
        return [document_response(doc) for doc in docs]
    finally:
        conn.close()

def check_folder(conn: sqlite3.Connection, folder_id: int | None) -> None:
    if folder_id is not None and conn.execute(
        "SELECT 1 FROM folders WHERE id = ?", (folder_id,)
    ).fetchone() is None:
        raise HTTPException(status_code=404, detail="Folder not found")

def save_document(filename: str, class_name: str, text: str, folder_id: int | None = None) -> dict:
    # Saves a document into a specific folder
    conn = connect()
    try:
        check_folder(conn, folder_id)
        cursor = conn.execute(
            "INSERT INTO documents (filename, class_name, markdown, folder_id) VALUES (?, ?, ?, ?)",
            (filename, class_name.strip(), text.strip(), folder_id),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM documents WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        return document_response(row)
    finally:
        conn.close()

class TextUpload(BaseModel):
    text: str
    class_name: str
    title: str | None = None
    folder_id: int | None = None

@router.post("/text", response_model=DocumentResponse, status_code=201)
def upload_text(body: TextUpload):
    if not body.class_name.strip():
        raise HTTPException(status_code=400, detail="Class name cannot be empty")
    text = body.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    if len(text) > MAX_TEXT_CHARS:
        raise HTTPException(status_code=400, detail=f"Text is too long (max {MAX_TEXT_CHARS:,} characters)")
    title = (body.title or "").strip()
    if not title:
        first_line = text.splitlines()[0].strip()
        title = first_line[:50] + ("…" if len(first_line) > 50 else "")
    return save_document(title, body.class_name, text, body.folder_id)

@router.post("", response_model=DocumentResponse, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    class_name: str = Form(...),
    folder_id: int | None = Form(None),
):
    # Upload any type of document excluding ppt and doc (depreciated, use pptx or docx)
    
    filename = file.filename or ""
    if not class_name.strip():
        raise HTTPException(status_code=400, detail="Class name cannot be empty")

    suffix = Path(filename).suffix.lower()
    if suffix == ".ppt" or suffix == "doc":
        raise HTTPException(status_code=400, detail="Old .ppt files are not supported nor is doc. Save it as .pptx or docx and try again.")
    if suffix not in {".txt", ".md", ".pdf", ".docx", ".pptx"}:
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
        elif suffix == ".pptx":
            # Slow when the deck has images (vision model), so keep it off the event loop.
            text = await run_in_threadpool(extract_pptx, data)
        else:
            doc = Document(BytesIO(data))
            text = "\n\n".join(p.text for p in doc.paragraphs)
    except (UnicodeDecodeError, fitz.FileDataError, ValueError, OSError, RuntimeError, BadZipFile, PackageNotFoundError, KeyError) as exc:
        raise HTTPException(status_code=400, detail="Could not read this file") from exc

    if not text.strip():
        raise HTTPException(status_code=400, detail="No readable text found in file")

    return save_document(filename, class_name, text, folder_id)

class DocumentUpdate(BaseModel):
    folder_id: int | None = None  # null moves the document out of its folder

@router.patch("/{document_id}", response_model=DocumentResponse)
def update_document(document_id: int, body: DocumentUpdate):
    """Move a document into a folder, or out of one by sending folder_id: null."""
    conn = connect()
    try:
        check_folder(conn, body.folder_id)
        cursor = conn.execute(
            "UPDATE documents SET folder_id = ? WHERE id = ?", (body.folder_id, document_id)
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Document not found")
        conn.commit()
        row = conn.execute("SELECT * FROM documents WHERE id = ?", (document_id,)).fetchone()
        return document_response(row)
    finally:
        conn.close()

@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: int):
    """Permanently delete a document along with its generated study materials."""
    conn = connect()
    try:
        cursor = conn.execute("DELETE FROM documents WHERE id = ?", (document_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Document not found")
        conn.commit()
    finally:
        conn.close()
    return Response(status_code=204)

@router.post("/{document_id}/generate", response_model=Materials)
def generated_document_materials(document_id: int):
    doc = get_document(document_id)
    generated_material = generate_material(doc["markdown"])
    conn = connect()
    try:
        conn.execute(
            "UPDATE documents SET materials_json = ? WHERE id = ?",
            (generated_material.model_dump_json(), document_id),
        )
        conn.commit()
    finally:
        conn.close()
    return generated_material
