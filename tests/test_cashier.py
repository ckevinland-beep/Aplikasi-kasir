
"""Pengujian Simple Cashier - Minggu 13."""

import sqlite3
import tempfile
from pathlib import Path

from models.product import Product
from models.cart_item import CartItem
from models.order import Order
from models.product_catalog import ProductCatalog
from services.cart_service import Cart
from services.order_queue import OrderQueue
from repositories.database import (
    DatabaseUnavailable,
    create_schema,
    get_connection,
)
from repositories.product_repository import ProductRepository
from repositories.order_repository import OrderRepository
from utils.validators import (
    parse_quantity,
    validate_product_found,
    validate_quantity,
    validate_stock,
)


def contoh_produk():
    return Product("P001", "Indomie", 3000, 20)


def test_cart_item_mengikuti_harga_produk():
    product = contoh_produk()
    item = CartItem(product, 2)

    assert item.subtotal() == 6000

    product.change_price(4000)
    assert item.subtotal() == 8000


def test_cart_total_dan_clear():
    cart = Cart()
    product = contoh_produk()

    cart.add(product, 2)
    cart.add(Product("P002", "Teh", 2000, 10), 3)

    assert cart.total() == 12000
    assert not cart.is_empty()

    cart.clear()

    assert cart.is_empty()
    assert cart.total() == 0


def test_catalog_dictionary_dan_search():
    catalog = ProductCatalog()
    product = contoh_produk()

    catalog.add(product)
    catalog.add(Product("P002", "Teh Botol", 5000, 10))

    assert catalog.get("P001") is product
    assert len(catalog.all()) == 2
    assert len(catalog.search("teh")) == 1

    catalog.remove("P001")
    assert catalog.get("P001") is None


def test_database_tidak_tersedia_ditangani():
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "tidak_ada" / "cashier.db"
        repository = ProductRepository(str(path))

        try:
            repository.load()
        except DatabaseUnavailable:
            pass
        else:
            raise AssertionError("DatabaseUnavailable seharusnya terjadi")


def test_encapsulation_product():
    product = contoh_produk()

    assert product.price == 3000
    assert product.stock == 20

    product.change_price(4000)
    assert product.price == 4000

    product.reduce_stock(5)
    assert product.stock == 15


def test_order_menyimpan_total_sebagai_angka():
    order = Order("ORD-001", [], 15000)

    assert order.total == 15000
    assert isinstance(order.total, int)
    assert order.item_count() == 0


def test_persistence_round_trip():
    with tempfile.TemporaryDirectory() as temp:
        path = str(Path(temp) / "cashier.db")
        schema_path = "data/schema.sql"

        create_schema(path, schema_path)

        product_repository = ProductRepository(path)
        order_repository = OrderRepository(path)

        product = contoh_produk()
        product_repository.save([product])

        loaded_products = product_repository.load()

        assert len(loaded_products) == 1
        assert loaded_products[0].code == "P001"
        assert loaded_products[0].stock == 20

        order = Order("ORD-001", [], 6000)
        order_repository.save(order)

        loaded_orders = order_repository.load()

        assert len(loaded_orders) == 1
        assert loaded_orders[0].order_id == "ORD-001"
        assert loaded_orders[0].total == 6000


def test_polymorphism_deskripsi():
    product = contoh_produk()

    assert product.get_description() == "Indomie"


def test_product_tidak_ditemukan_error():
    try:
        validate_product_found(None, "P999")
    except ValueError:
        pass
    else:
        raise AssertionError("Produk tidak ditemukan seharusnya error")


def test_quantity_0_error():
    try:
        validate_quantity(0)
    except ValueError:
        pass
    else:
        raise AssertionError("Quantity 0 seharusnya error")


def test_quantity_2_berhasil():
    product = contoh_produk()

    assert product.subtotal(2) == 6000
    assert parse_quantity("2") == 2


def test_quantity_bukan_angka_error():
    try:
        parse_quantity("abc")
    except ValueError:
        pass
    else:
        raise AssertionError("Input bukan angka seharusnya error")


def test_quantity_negatif_error():
    try:
        validate_quantity(-2)
    except ValueError:
        pass
    else:
        raise AssertionError("Quantity negatif seharusnya error")


def test_queue_fifo_stack_lifo():
    queue = OrderQueue()

    order1 = Order("ORD-001", [], 1000)
    order2 = Order("ORD-002", [], 2000)

    queue.enqueue(order1)
    queue.enqueue(order2)

    assert queue.dequeue() is order1
    assert queue.dequeue() is order2
    assert queue.is_empty()


def test_reduce_stock_gagal_tidak_mengubah():
    product = contoh_produk()

    try:
        product.reduce_stock(25)
    except ValueError:
        pass
    else:
        raise AssertionError("Pengurangan stok berlebih seharusnya error")

    assert product.stock == 20


def test_stock_kurang_error():
    product = contoh_produk()

    try:
        validate_stock(product, 25)
    except ValueError:
        pass
    else:
        raise AssertionError("Stok tidak cukup seharusnya error")


def test_database_connection_ditutup_setelah_with():
    with tempfile.TemporaryDirectory() as temp:
        path = str(Path(temp) / "connection.db")

        context = get_connection(path)

        with context as connection:
            connection.execute(
                "CREATE TABLE test_connection (id INTEGER)"
            )
            connection.execute(
                "INSERT INTO test_connection VALUES (1)"
            )

        try:
            connection.execute("SELECT 1")
        except sqlite3.ProgrammingError:
            pass
        else:
            raise AssertionError("Koneksi seharusnya sudah ditutup")

        check = sqlite3.connect(path)
        try:
            result = check.execute(
                "SELECT COUNT(*) FROM test_connection"
            ).fetchone()[0]

            assert result == 1
        finally:
            check.close()


def test_database_connection_rollback_dan_ditutup():
    with tempfile.TemporaryDirectory() as temp:
        path = str(Path(temp) / "rollback.db")

        check = sqlite3.connect(path)
        try:
            check.execute(
                "CREATE TABLE test_rollback (id INTEGER)"
            )
            check.commit()
        finally:
            check.close()

        context = get_connection(path)

        try:
            with context as connection:
                connection.execute(
                    "INSERT INTO test_rollback VALUES (1)"
                )
                raise ValueError("Simulasi kegagalan transaksi")
        except ValueError:
            pass
        else:
            raise AssertionError("Error seharusnya diteruskan")

        try:
            connection.execute("SELECT 1")
        except sqlite3.ProgrammingError:
            pass
        else:
            raise AssertionError("Koneksi seharusnya sudah ditutup")

        check = sqlite3.connect(path)
        try:
            result = check.execute(
                "SELECT COUNT(*) FROM test_rollback"
            ).fetchone()[0]

            assert result == 0
        finally:
            check.close()


def main():
    tests = [
        (name, function)
        for name, function in globals().copy().items()
        if name.startswith("test_") and callable(function)
    ]

    tests.sort(key=lambda item: item[0])

    berhasil = 0

    print("\n=== SIMPLE CASHIER TEST ===")

    for name, function in tests:
        try:
            function()
            print(f"[PASS] {name}")
            berhasil += 1
        except Exception as error:
            print(f"[FAIL] {name}: {error}")

    print("\n=== TEST RESULT ===")
    print(f"Berhasil: {berhasil}/{len(tests)}")
    print(f"Gagal: {len(tests) - berhasil}/{len(tests)}")

    return berhasil == len(tests)


if __name__ == "__main__":
    if not main():
        raise SystemExit(1)
