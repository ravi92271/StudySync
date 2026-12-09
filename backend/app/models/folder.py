from pydantic import BaseModel, Field

CREATE_FOLDERS_TABLE = """
CREATE TABLE IF NOT EXISTS folders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

class FolderCreate(BaseModel):
    name: str = Field(max_length=60)

class FolderResponse(BaseModel):
    id: int
    name: str
    created_at: str
