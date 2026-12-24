
"""CheckoutService — Minggu 13.

Urutan checkout dipindahkan ke lapisan service supaya event handler GUI
tetap tipis. Aturan PRD §7 W13: jangan menaruh business logic di dalam
handler tombol — GUI hanya memanggil, service yang tahu urutannya.

Di Minggu 13 order masih berhenti di antrean (memori). Penyimpanan ke
database adalah pekerjaan Minggu 14.
"""

from models.order import Order
from utils.validators import validate_stock


class CheckoutService:
    def __init__(self, queue):
        self.queue = queue
        # Nomor urut sementara.
        self.counter = 0

    def next_order_id(self):
        self.counter += 1
        return f"ORD-{self.counter:03}"

    def checkout(self, cart):
        if cart.is_empty():
            raise ValueError("Keranjang masih kosong")

        # Periksa seluruh item lebih dahulu.
        for item in cart.items:
            validate_stock(item.product, item.quantity)

        # Kurangi stock setelah semua item lolos validasi.
        for item in cart.items:
            item.product.reduce_stock(item.quantity)

        order = Order(
            self.next_order_id(),
            list(cart.items),
            cart.total()
        )

        self.queue.enqueue(order)
        cart.clear()

        return order
