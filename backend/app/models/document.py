from pydantic import BaseModel

CREATE_DOCUMENTS_TABLE = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    class_name TEXT NOT NULL,
    markdown TEXT NOT NULL,
    uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

class DocumentResponse(BaseModel):
    id: int
    filename: str
    class_name: str
    markdown: str
    uploaded_at: str