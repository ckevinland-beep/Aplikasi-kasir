
"""Koneksi database - Minggu 13.

Koneksi SQLite dikelola menggunakan context manager agar selalu
ditutup setelah blok with selesai.
"""

import sqlite3

DATABASE_PATH = "data/cashier.db"
SCHEMA_PATH = "data/schema.sql"


class DatabaseUnavailable(Exception):
    """Database tidak dapat dipakai: belum dibuat, rusak, atau terkunci."""


class Connection:
    """Koneksi yang menutup dirinya sendiri di akhir blok with."""

    def __init__(self, path=DATABASE_PATH):
        self.connection = sqlite3.connect(path)

        # Hasil query dapat diakses seperti dictionary.
        self.connection.row_factory = sqlite3.Row

        # Mengaktifkan pemeriksaan foreign key SQLite.
        self.connection.execute("PRAGMA foreign_keys = ON")

    def __enter__(self):
        # Mengembalikan koneksi SQLite biasa.
        return self.connection

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            if exc_type is None:
                # Transaksi berhasil.
                self.connection.commit()
            else:
                # Transaksi dibatalkan jika terjadi error.
                self.connection.rollback()
        finally:
            # Koneksi selalu ditutup.
            self.connection.close()

        # Error tetap diteruskan kepada pemanggil.
        return False


def get_connection(path=DATABASE_PATH):
    return Connection(path)


def create_schema(path=DATABASE_PATH, schema_path=SCHEMA_PATH):
    with open(schema_path) as file:
        schema = file.read()

    with get_connection(path) as connection:
        connection.executescript(schema)
