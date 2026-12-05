"""Koneksi database - Minggu 09.

Satu-satunya tempat yang tahu bahwa databasenya kebetulan SQLite.
"""

import sqlite3
from contextlib import contextmanager

DATABASE_PATH = "data/cashier.db"
SCHEMA_PATH = "data/schema.sql"


class DatabaseUnavailable(Exception):
    """Database tidak dapat dipakai: belum dibuat, rusak, atau terkunci."""


@contextmanager
def get_connection(path=DATABASE_PATH):
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        with connection:
            yield connection
    finally:
        connection.close()


def create_schema(path=DATABASE_PATH, schema_path=SCHEMA_PATH):
    with open(schema_path) as file:
        schema = file.read()

    with get_connection(path) as connection:
        connection.executescript(schema)
