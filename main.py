"""Simple Cashier - Minggu 11 (Transaction Processing).

Menu interaktif untuk mengelola katalog, keranjang belanja,
checkout, dan antrean order.
"""

from models.product_catalog import ProductCatalog
from models.order import Order
from repositories.database import DatabaseUnavailable
from repositories.order_repository import OrderRepository
from repositories.product_repository import ProductRepository
from services.cart_service import Cart
from services.order_queue import OrderQueue
from utils.validators import (
    parse_quantity,
    validate_product_found,
    validate_stock,
)

# ------------------------------------------------------------------
# Minggu 11.1 - Menu
# ------------------------------------------------------------------

MENU = """
=========================
     SIMPLE CASHIER
=========================

1. Product List
2. Search Product
3. Add to Cart
4. View Cart
5. Checkout
6. Order Queue
0. Exit
"""


def show_menu():
    print(MENU)
    
def read_input(prompt):
    """Membaca input pengguna dan menangani pembatalan input."""
    try:
        value = input(prompt).strip()

        if value == "\x04":
            return None

        return value

    except EOFError:
        return None


# ------------------------------------------------------------------
# Minggu 10.2 - Fungsi penampil produk
# ------------------------------------------------------------------

def format_product(product):
    return f"{product.code:6} {product.name:15} {product.price:>7} {product.stock:>6}"


def show_header():
    print(f"{'CODE':6} {'NAME':15} {'PRICE':>7} {'STOCK':>6}")
    print("-" * 37)


def show_products(catalog):
    products = catalog.all()

    if not products:
        print("Katalog kosong.")
        return

    show_header()

    for product in products:
        print(format_product(product))

    print(f"\n{len(products)} produk.")


def search_product(catalog):
    keyword = read_input("Kata kunci: ")

    if keyword is None:
        print("Pencarian dibatalkan.")
        return

    if not keyword:
        print("Kata kunci kosong.")
        return

    results = catalog.search(keyword)

    if not results:
        print(f"Tidak ada produk yang cocok dengan '{keyword}'.")
        return

    show_header()

    for product in results:
        print(format_product(product))

    print(f"\n{len(results)} hasil.")



# ------------------------------------------------------------------
# Minggu 11.2 - Keranjang belanja
# ------------------------------------------------------------------

def add_to_cart(catalog, cart):
    code = read_input("Kode produk: ")

    if code is None:
        print("Penambahan produk dibatalkan.")
        return

    try:
        product = validate_product_found(catalog.get(code), code)

        quantity_text = read_input("Jumlah: ")

        if quantity_text is None:
            print("Penambahan produk dibatalkan.")
            return

        quantity = parse_quantity(quantity_text)

        # Hitung jumlah produk yang sudah ada di keranjang.
        quantity_in_cart = sum(
            item.quantity
            for item in cart.items
            if item.product.code == product.code
        )

        # Validasi stok yang masih tersedia.
        

        validate_stock(product, quantity + quantity_in_cart)
        
        cart.add(product, quantity)
        print(
            f"{product.name} x{quantity} "
            "berhasil ditambahkan ke keranjang."
        )

    except ValueError as error:
        print(f"Error: {error}")


def show_cart(cart):
    if cart.is_empty():
        print("Keranjang masih kosong.")
        return

    print("\n========== SHOPPING CART ==========")
    print(f"{'PRODUCT':20} {'QTY':>5} {'SUBTOTAL':>12}")
    print("-" * 40)

    for item in cart.items:
        print(
            f"{item.product.name:20} "
            f"{item.quantity:>5} "
            f"{item.subtotal():>12}"
        )

    print("-" * 40)
    print(f"{'TOTAL':26} {cart.total():>12}")


# ------------------------------------------------------------------
# Minggu 11.3 - Transaction Processing
# ------------------------------------------------------------------

def checkout(cart, catalog, product_repository, order_repository, queue):
    if cart.is_empty():
        print("Keranjang masih kosong. Tidak ada yang bisa di-checkout.")
        return

    # Periksa seluruh item lebih dahulu sebelum mengubah stok.
    for item in cart.items:
        if item.quantity > item.product.stock:
            print(
                f"Checkout dibatalkan: {item.product.name} - "
                f"stock {item.product.stock}, diminta {item.quantity}."
            )
            return

    # Kurangi stok setelah seluruh item lolos pemeriksaan.
    for item in cart.items:
        item.product.reduce_stock(item.quantity)

    # Buat order dari isi keranjang.
    order = Order(
        order_repository.next_order_id(),
        list(cart.items),
        cart.total(),
    )

    # Masukkan order ke antrean dan simpan ke database.
    queue.enqueue(order)
    order_repository.save(queue.dequeue())

    # Simpan perubahan stok produk.
    product_repository.save(catalog.all())

    print(f"Order {order.order_id} dibuat. Total {order.total}.")
    print(f"{order.item_count()} item masuk antrean.")

    # Kosongkan keranjang setelah transaksi berhasil disimpan.
    cart.clear()


# ------------------------------------------------------------------
# Minggu 11.4 - Menampilkan antrean order
# ------------------------------------------------------------------

def show_order_queue(order_repository):
    orders = order_repository.load()

    if not orders:
        print("Belum ada order dalam antrean.")
        return

    for order in orders:
        jumlah_item = order.item_count()
        print(
            f"{order.order_id:10} {order.status:8} "
            f"total {order.total:>7} {jumlah_item} item"
        )

    print(f"\n{len(orders)} order.")


# ------------------------------------------------------------------
# Fungsi pemuatan katalog
# ------------------------------------------------------------------

def load_catalog(product_repository):
    catalog = ProductCatalog()

    for product in product_repository.load():
        catalog.add(product)

    return catalog


# ------------------------------------------------------------------
# Minggu 11.5 - Loop utama
# ------------------------------------------------------------------


def main():
    product_repository = ProductRepository()
    order_repository = OrderRepository()

    cart = Cart()
    queue = OrderQueue()

    try:
        catalog = load_catalog(product_repository)

    except DatabaseUnavailable as error:
        print(f"Database tidak tersedia: {error}")
        print("Jalankan lebih dulu: python -m scripts.init_db")
        return

    if not catalog.all():
        print("Database kosong atau belum dibuat.")
        print("Jalankan lebih dulu: python -m scripts.init_db")
        return

    while True:
        show_menu()

        choice = read_input("Choose: ")

        if choice is None:
            print("\nSampai jumpa.")
            return

        try:
            if choice == "1":
                show_products(catalog)

            elif choice == "2":
                search_product(catalog)

            elif choice == "3":
                add_to_cart(catalog, cart)

            elif choice == "4":
                show_cart(cart)

            elif choice == "5":
                checkout(
                    cart,
                    catalog,
                    product_repository,
                    order_repository,
                    queue,
                )

            elif choice == "6":
                show_order_queue(order_repository)

            elif choice == "0":
                print("Sampai jumpa.")
                return

            else:
                print(
                    f"Pilihan '{choice}' tidak dikenal. "
                    "Masukkan angka 0-6."
                )

        except DatabaseUnavailable as error:
            print(f"\nDatabase tidak tersedia: {error}")
            print("Jalankan lebih dulu: python -m scripts.init_db")

        except (EOFError, KeyboardInterrupt):
            print("\nOperasi dibatalkan.")

if __name__ == "__main__":
    main()