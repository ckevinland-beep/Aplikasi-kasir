import sqlite3

from models.order import Order
from repositories.database import (
    DATABASE_PATH,
    DatabaseUnavailable,
    get_connection,
)


class OrderRepository:
    def __init__(self, path=DATABASE_PATH):
        self.path = path

    def load(self):
        orders = []

        try:
            with get_connection(self.path) as connection:
                rows = connection.execute(
                    """
                    SELECT order_id, total, status
                    FROM orders
                    ORDER BY order_id
                    """
                ).fetchall()

                for row in rows:
                    items = connection.execute(
                        """
                        SELECT code, quantity
                        FROM order_items
                        WHERE order_id = ?
                        """,
                        (row["order_id"],),
                    ).fetchall()

                    orders.append(
                        Order(
                            row["order_id"],
                            [dict(item) for item in items],
                            row["total"],
                            row["status"],
                        )
                    )

            return orders

        except sqlite3.Error as error:
            raise DatabaseUnavailable(
                f"Gagal memuat order dari database: {error}"
            ) from error

    def save(self, order):
        """Simpan satu order beserta seluruh itemnya."""
        try:
            with get_connection(self.path) as connection:
                connection.execute(
                    """
                    INSERT INTO orders (order_id, total, status)
                    VALUES (?, ?, ?)
                    """,
                    (order.order_id, order.total, order.status),
                )

                for item in order.items:
                    connection.execute(
                        """
                        INSERT INTO order_items (order_id, code, quantity)
                        VALUES (?, ?, ?)
                        """,
                        (
                            order.order_id,
                            item.product.code,
                            item.quantity,
                        ),
                    )

        except sqlite3.Error as error:
            raise DatabaseUnavailable(
                f"Gagal menyimpan order ke database: {error}"
            ) from error

    def next_order_id(self):
        try:
            with get_connection(self.path) as connection:
                row = connection.execute(
                    "SELECT COUNT(*) AS n FROM orders"
                ).fetchone()

            return f"ORD-{row['n'] + 1:03d}"

        except sqlite3.Error as error:
            raise DatabaseUnavailable(
                f"Gagal mengambil ID order: {error}"
            ) from error
