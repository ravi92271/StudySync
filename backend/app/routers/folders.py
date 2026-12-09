import sqlite3

from fastapi import APIRouter, HTTPException, Response

from app.db import connect
from app.models.folder import FolderCreate, FolderResponse

router = APIRouter(prefix="/folders", tags=["folders"])


def clean_name(name: str) -> str:
    name = name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Folder name cannot be empty")
    return name


@router.get("", response_model=list[FolderResponse])
def get_folders():
    conn = connect()
    try:
        rows = conn.execute("SELECT * FROM folders ORDER BY name COLLATE NOCASE").fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


@router.post("", response_model=FolderResponse, status_code=201)
def create_folder(body: FolderCreate):
    name = clean_name(body.name)
    conn = connect()
    try:
        try:
            cursor = conn.execute("INSERT INTO folders (name) VALUES (?)", (name,))
        except sqlite3.IntegrityError as exc:
            raise HTTPException(status_code=409, detail="A folder with that name already exists") from exc
        conn.commit()
        row = conn.execute("SELECT * FROM folders WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(row)
    finally:
        conn.close()


@router.patch("/{folder_id}", response_model=FolderResponse)
def rename_folder(folder_id: int, body: FolderCreate):
    name = clean_name(body.name)
    conn = connect()
    try:
        try:
            cursor = conn.execute("UPDATE folders SET name = ? WHERE id = ?", (name, folder_id))
        except sqlite3.IntegrityError as exc:
            raise HTTPException(status_code=409, detail="A folder with that name already exists") from exc
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Folder not found")
        conn.commit()
        row = conn.execute("SELECT * FROM folders WHERE id = ?", (folder_id,)).fetchone()
        return dict(row)
    finally:
        conn.close()


@router.delete("/{folder_id}", status_code=204)
def delete_folder(folder_id: int):
    """Delete a folder. Its documents are kept and become unfiled."""
    conn = connect()
    try:
        conn.execute("UPDATE documents SET folder_id = NULL WHERE folder_id = ?", (folder_id,))
        cursor = conn.execute("DELETE FROM folders WHERE id = ?", (folder_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Folder not found")
        conn.commit()
    finally:
        conn.close()
    return Response(status_code=204)
