import sqlite3
from pathlib import Path

from app.models.document import CREATE_DOCUMENTS_TABLE
from app.models.folder import CREATE_FOLDERS_TABLE

DB_ROUTE = Path(__file__).resolve().parent / "data" / "studysync.db"


def connect() -> sqlite3.Connection:
    """Open the SQLite database, creating or upgrading tables as needed."""
    DB_ROUTE.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_ROUTE)
    conn.row_factory = sqlite3.Row

    conn.execute(CREATE_FOLDERS_TABLE)
    conn.execute(CREATE_DOCUMENTS_TABLE)
    columns = {row["name"] for row in conn.execute("PRAGMA table_info(documents)")}
    if "materials_json" not in columns:
        conn.execute("ALTER TABLE documents ADD COLUMN materials_json TEXT")
    if "folder_id" not in columns:
        conn.execute("ALTER TABLE documents ADD COLUMN folder_id INTEGER")
    conn.commit()
    return conn
