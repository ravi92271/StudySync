from pydantic import BaseModel
from app.models.materials import Materials

CREATE_DOCUMENTS_TABLE = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    class_name TEXT NOT NULL,
    markdown TEXT NOT NULL,
    uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
    materials_json TEXT,
    folder_id INTEGER
);
"""

class DocumentResponse(BaseModel):
    id: int
    filename: str
    class_name: str
    markdown: str
    uploaded_at: str
    folder_id: int | None = None
    materials: Materials | None = None