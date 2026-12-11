"""Database layer: every SQL query lives in this file.

We use aiosqlite (async SQLite) and write SQL by hand - no ORM.
All queries are PARAMETERIZED: values are passed separately using "?"
placeholders, never pasted into the SQL string.
"""

import os
from pathlib import Path

import aiosqlite

# The database file is stored next to this file by default.
# The FINANCE_DB_PATH environment variable lets the tests use a temporary
# database so the real finance.db is never touched.
DEFAULT_DATABASE_PATH = Path(__file__).parent / "finance.db"


def get_database_path() -> str:
    """Return the path of the SQLite file (read at call time, so tests can change it)."""
    return os.getenv("FINANCE_DB_PATH", str(DEFAULT_DATABASE_PATH))


async def init_db() -> None:
    """Create the records table if it does not exist (called at startup)."""
    # "async with" opens the connection and ALWAYS closes it afterwards.
    async with aiosqlite.connect(get_database_path()) as connection:
        await connection.execute(
            """
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                type TEXT NOT NULL,
                date TEXT NOT NULL,
                category TEXT NOT NULL
            )
            """
        )
        await connection.commit()


async def create_record(
    title: str, amount: float, record_type: str, date: str, category: str
) -> int:
    """Insert a new row and return its generated id."""
    async with aiosqlite.connect(get_database_path()) as connection:
        cursor = await connection.execute(
            "INSERT INTO records (title, amount, type, date, category) "
            "VALUES (?, ?, ?, ?, ?)",
            (title, amount, record_type, date, category),
        )
        await connection.commit()  # without commit the insert is lost
        return cursor.lastrowid  # id created by AUTOINCREMENT


async def get_all_records() -> list[dict]:
    """Return every record as a list of dictionaries (empty list if none)."""
    async with aiosqlite.connect(get_database_path()) as connection:
        connection.row_factory = aiosqlite.Row  # rows behave like dicts
        cursor = await connection.execute("SELECT * FROM records ORDER BY id")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def get_record_by_id(record_id: int) -> dict | None:
    """Return one record, or None if the id does not exist."""
    async with aiosqlite.connect(get_database_path()) as connection:
        connection.row_factory = aiosqlite.Row
        cursor = await connection.execute(
            "SELECT * FROM records WHERE id = ?", (record_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None


async def delete_record_by_id(record_id: int) -> bool:
    """Delete a record. Return True if a row was deleted, False if id not found."""
    async with aiosqlite.connect(get_database_path()) as connection:
        cursor = await connection.execute(
            "DELETE FROM records WHERE id = ?", (record_id,)
        )
        await connection.commit()
        return cursor.rowcount > 0  # rowcount = number of deleted rows