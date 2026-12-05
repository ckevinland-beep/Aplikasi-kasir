import sqlite3

from models.product import Product
from repositories.database import (
    DATABASE_PATH,
    DatabaseUnavailable,
    get_connection,
)


class ProductRepository:
    def __init__(self, path=DATABASE_PATH):
        self.path = path

    def load(self):
        try:
            with get_connection(self.path) as connection:
                rows = connection.execute(
                    "SELECT code, name, price, stock FROM products"
                ).fetchall()

            products = []
            for row in rows:
                products.append(
                    Product(
                        row["code"],
                        row["name"],
                        row["price"],
                        row["stock"],
                    )
                )

            return products

        except sqlite3.Error as error:
            raise DatabaseUnavailable(
                f"Database tidak dapat diakses: {error}"
            ) from error

    def save(self, products):
        try:
            with get_connection(self.path) as connection:
                for product in products:
                    connection.execute(
                        """
                        INSERT OR REPLACE INTO products
                        (code, name, price, stock)
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            product.code,
                            product.name,
                            product.price,
                            product.stock,
                        ),
                    )

        except sqlite3.Error as error:
            raise DatabaseUnavailable(
                f"Gagal menyimpan produk ke database: {error}"
            ) from error

    def get(self, code):
        try:
            with get_connection(self.path) as connection:
                row = connection.execute(
                    """
                    SELECT code, name, price, stock
                    FROM products
                    WHERE code = ?
                    """,
                    (code,),
                ).fetchone()

            if row is None:
                return None

            return Product(
                row["code"],
                row["name"],
                row["price"],
                row["stock"],
            )

        except sqlite3.Error as error:
            raise DatabaseUnavailable(
                f"Gagal mengambil produk dari database: {error}"
            ) from error
