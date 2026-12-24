
"""Desktop GUI Simple Cashier — Minggu 13."""

import tkinter as tk
from tkinter import ttk

from services.checkout_service import CheckoutService
from utils.validators import (
    validate_product_found,
    parse_quantity,
)


JUDUL = "Simple Cashier"


def format_rupiah(amount):
    return f"Rp{amount:,.0f}".replace(",", ".")


class CashierApp:
    def __init__(self, root, catalog, cart, queue):
        # Catalog, cart, dan queue dibuat di luar lalu diberikan ke GUI.
        self.root = root
        self.catalog = catalog
        self.cart = cart
        self.queue = queue
        self.checkout_service = CheckoutService(queue)

        self.root.title(JUDUL)
        self.root.minsize(720, 480)

        self._build_header()
        self._build_body()
        self._build_status()

        self.refresh_products()
        self.refresh_cart()

    # ---------------------------------------------------------
    # Penyusunan tampilan
    # ---------------------------------------------------------

    def _build_header(self):
        header = ttk.Frame(self.root, padding=12)
        header.pack(fill="x")

        ttk.Label(
            header,
            text=JUDUL,
            font=("TkDefaultFont", 16, "bold")
        ).pack(anchor="w")

        ttk.Separator(
            self.root,
            orient="horizontal"
        ).pack(fill="x")

    def _build_body(self):
        self.body = ttk.Frame(self.root, padding=12)
        self.body.pack(fill="both", expand=True)

        self.body.columnconfigure(0, weight=3)
        self.body.columnconfigure(1, weight=2)
        self.body.rowconfigure(0, weight=1)

        self._build_product_panel()
        self._build_cart_panel()

    def _build_product_panel(self):
        panel = ttk.Labelframe(
            self.body,
            text="Produk",
            padding=8
        )
        panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 8)
        )

        panel.rowconfigure(0, weight=1)
        panel.columnconfigure(0, weight=1)

        self.product_tree = ttk.Treeview(
            panel,
            columns=("code", "name", "price", "stock"),
            show="headings",
            selectmode="browse",
        )

        for kolom, judul, lebar, rata in (
            ("code", "Code", 70, "w"),
            ("name", "Name", 180, "w"),
            ("price", "Price", 90, "e"),
            ("stock", "Stock", 60, "e"),
        ):
            self.product_tree.heading(kolom, text=judul)
            self.product_tree.column(
                kolom,
                width=lebar,
                anchor=rata
            )

        self.product_tree.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        form = ttk.Frame(panel, padding=(0, 8, 0, 0))
        form.grid(row=1, column=0, sticky="ew")

        ttk.Label(form, text="Jumlah:").pack(side="left")

        self.quantity = tk.StringVar(value="1")

        ttk.Entry(
            form,
            textvariable=self.quantity,
            width=6
        ).pack(side="left", padx=6)

        ttk.Button(
            form,
            text="Add",
            command=self.on_add
        ).pack(side="left")

    def _build_cart_panel(self):
        panel = ttk.Labelframe(
            self.body,
            text="Cart",
            padding=8
        )
        panel.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        panel.rowconfigure(0, weight=1)
        panel.columnconfigure(0, weight=1)

        self.cart_tree = ttk.Treeview(
            panel,
            columns=("name", "qty", "subtotal"),
            show="headings",
        )

        for kolom, judul, lebar, rata in (
            ("name", "Name", 130, "w"),
            ("qty", "Qty", 50, "center"),
            ("subtotal", "Subtotal", 100, "e"),
        ):
            self.cart_tree.heading(kolom, text=judul)
            self.cart_tree.column(
                kolom,
                width=lebar,
                anchor=rata
            )

        self.cart_tree.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        footer = ttk.Frame(panel, padding=(0, 8, 0, 0))
        footer.grid(row=1, column=0, sticky="ew")
        footer.columnconfigure(0, weight=1)

        ttk.Label(
            footer,
            text="TOTAL",
            font=("TkDefaultFont", 10, "bold")
        ).grid(row=0, column=0, sticky="w")

        self.total = tk.StringVar(value="Rp0")

        ttk.Label(
            footer,
            textvariable=self.total,
            font=("TkDefaultFont", 11, "bold")
        ).grid(row=0, column=1, padx=8)

        ttk.Button(
            footer,
            text="CHECKOUT",
            command=self.on_checkout
        ).grid(row=0, column=2)

    def _build_status(self):
        self.status = tk.StringVar(value="Siap.")

        status_bar = ttk.Label(
            self.root,
            textvariable=self.status,
            relief="sunken",
            anchor="w",
            padding=6
        )
        status_bar.pack(fill="x", side="bottom")

    # ---------------------------------------------------------
    # Refresh tampilan
    # ---------------------------------------------------------

    def refresh_products(self):
        """Gambar ulang tabel dari catalog."""

        self.product_tree.delete(
            *self.product_tree.get_children()
        )

        for product in self.catalog.all():
            self.product_tree.insert(
                "",
                "end",
                iid=product.code,
                values=(
                    product.code,
                    product.get_description(),
                    format_rupiah(product.price),
                    product.stock,
                ),
            )

    def refresh_cart(self):
        self.cart_tree.delete(
            *self.cart_tree.get_children()
        )

        for item in self.cart.items:
            self.cart_tree.insert(
                "",
                "end",
                values=(
                    item.product.name,
                    item.quantity,
                    format_rupiah(item.subtotal()),
                ),
            )

        self.total.set(
            format_rupiah(self.cart.total())
        )

    # ---------------------------------------------------------
    # Handler tombol
    # ---------------------------------------------------------

    def selected_code(self):
        selected = self.product_tree.selection()

        if not selected:
            return None

        return selected[0]

    def set_status(self, message):
        self.status.set(message)

    def on_add(self):
        code = self.selected_code()

        if code is None:
            self.set_status("Pilih dulu produk pada tabel.")
            return

        try:
            product = validate_product_found(
                self.catalog.get(code),
                code
            )

            quantity = parse_quantity(
                self.quantity.get()
            )

        except ValueError as error:
            self.set_status(f"Gagal: {error}")
            return

        self.cart.add(product, quantity)
        self.refresh_cart()

        self.set_status(
            f"{product.name} x{quantity} masuk keranjang."
        )

    def on_checkout(self):
        try:
            order = self.checkout_service.checkout(self.cart)

        except ValueError as error:
            self.set_status(
                f"Checkout dibatalkan: {error}"
            )
            return

        # Stock berkurang di dalam service.
        self.refresh_products()
        self.refresh_cart()

        self.set_status(
            f"Order {order.order_id} masuk antrean. "
            f"Total {format_rupiah(order.total)}, "
            f"{order.item_count()} item."
        )


def run(catalog, cart, queue):
    root = tk.Tk()
    CashierApp(root, catalog, cart, queue)
    root.mainloop()
