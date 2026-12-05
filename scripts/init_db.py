"""Bangun database dari skema, lalu isi dengan data awal - Minggu 09."""

import csv
import sqlite3

from repositories.database import (
    DATABASE_PATH,
    DatabaseUnavailable,
    create_schema,
    get_connection,
)

PRODUCTS_CSV = "data/products.csv"


def migrate_products(path=DATABASE_PATH, csv_path=PRODUCTS_CSV):
    """Pindahkan data contoh dari CSV ke tabel products."""
    try:
        with open(csv_path, newline="") as file:
            rows = list(csv.DictReader(file))

        with get_connection(path) as connection:
            for row in rows:
                connection.execute(
                    """
                    INSERT OR IGNORE INTO products (code, name, price, stock)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        row["code"],
                        row["name"],
                        int(row["price"]),
                        int(row["stock"]),
                    ),
                )

        return len(rows)

    except (sqlite3.Error, OSError, csv.Error, ValueError) as error:
        raise DatabaseUnavailable(
            f"Gagal memigrasikan data produk: {error}"
        ) from error


def main():
    try:
        create_schema()
        print("Skema dibuat dari data/schema.sql")

        jumlah = migrate_products()
        print(f"{jumlah} produk dimigrasikan dari {PRODUCTS_CSV}")

        with get_connection() as connection:
            total = connection.execute(
                "SELECT COUNT(*) AS n FROM products"
            ).fetchone()

        print(f"Total produk di database: {total['n']}")
        print(f"Database siap: {DATABASE_PATH}")

    except DatabaseUnavailable as error:
        print(f"Database tidak tersedia: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
