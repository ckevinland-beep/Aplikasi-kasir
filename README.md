# Simple Cashier

Aplikasi kasir sederhana berbasis Python untuk mempelajari konsep Object-Oriented Programming (OOP), struktur data, file handling, database persistence, validasi, pengujian aplikasi, dan pengembangan Desktop GUI.

## Fitur

- Pengelolaan data produk.
- Encapsulation melalui property dan validasi.
- Inheritance dan polymorphism.
- Product catalog menggunakan list dan dictionary.
- Struktur data Stack dan Queue.
- Keranjang belanja dan perhitungan total.
- Pemrosesan checkout dan antrean order.
- Penyimpanan data menggunakan SQLite.
- Validasi jumlah dan ketersediaan stok produk.
- Penanganan kesalahan input dan database.
- Unit testing menggunakan Python.
- Desktop GUI menggunakan Tkinter.
- Context manager untuk pengelolaan koneksi database.
- Integrasi GUI dengan service dan model OOP.

## Menjalankan Aplikasi

Pastikan Python sudah terpasang.

Inisialisasi database:

```bash
python -m scripts.init_db
```

Jalankan aplikasi CLI:

```bash
python main.py
```

Jalankan aplikasi Desktop GUI:

```bash
python -m ui
```

Database SQLite disimpan di `data/cashier.db`.

**Catatan:** Pada implementasi Minggu 13, perubahan stok melalui GUI masih berada di memori. Persistensi perubahan stok setelah checkout GUI akan dikembangkan pada modul berikutnya.

## Menjalankan Pengujian

Jalankan seluruh unit test:

```bash
python -m tests.test_cashier
```

Pengujian mencakup:

- Cart item dan perhitungan total.
- Product catalog.
- Database persistence.
- Encapsulation dan polymorphism.
- Validasi jumlah produk.
- Validasi stok.
- Penanganan produk yang tidak ditemukan.
- Struktur data Queue dan Stack.
- Context manager koneksi database.
- Commit dan rollback transaksi database.

Hasil pengujian terakhir: **18/18 berhasil**.

## Struktur Proyek

```text
cashier-app/
|-- data/
|   |-- products.csv
|   |-- schema.sql
|-- models/
|-- repositories/
|   |-- database.py
|   |-- order_repository.py
|   |-- product_repository.py
|-- scripts/
|   |-- init_db.py
|-- services/
|   |-- cart_service.py
|   |-- checkout_service.py
|   |-- order_queue.py
|-- tests/
|   |-- test_cashier.py
|-- ui/
|   |-- __init__.py
|   |-- __main__.py
|   |-- app.py
|-- utils/
|   |-- validators.py
|-- main.py
|-- README.md
```

## Weekly Progress

| Minggu | Materi | Status |
|---|---|---|
| 01-08 | Materi dan checkpoint sebelumnya | Selesai |
| 09 | Database Persistence menggunakan SQLite | Selesai |
| 10 | CLI Application | Selesai |
| 11 | Cart, Order, dan Transaction Processing | Selesai |
| 12 | Validation, Error Handling, Debugging & Testing | Selesai |
| 13 | Desktop GUI + OOP Integration | Selesai |

## Teknologi

- Python
- SQLite
- Tkinter
- Git dan GitHub