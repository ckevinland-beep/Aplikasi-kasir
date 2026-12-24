
"""Titik masuk GUI — Minggu 13.

    python -m ui

Bagian ini yang menyiapkan data dan menyerahkannya ke GUI,
sehingga GUI sendiri tidak perlu tahu asal datanya.
"""

from models.product_catalog import ProductCatalog
from repositories.database import DatabaseUnavailable
from repositories.product_repository import ProductRepository
from services.cart_service import Cart
from services.order_queue import OrderQueue
from ui.app import run


def main():
    catalog = ProductCatalog()

    try:
        for product in ProductRepository().load():
            catalog.add(product)
    except DatabaseUnavailable as error:
        print(error)
        print("Jalankan lebih dulu: python -m scripts.init_db")
        return

    if not catalog.all():
        print("Database kosong. Jalankan lebih dulu: python -m scripts.init_db")
        return

    run(catalog, Cart(), OrderQueue())


if __name__ == "__main__":
    main()
