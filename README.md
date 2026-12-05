# Simple Cashier

Aplikasi kasir sederhana berbasis Python untuk mempelajari konsep Object-Oriented Programming (OOP), struktur data, file handling, database persistence, validasi, dan pengujian aplikasi.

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

## Menjalankan Aplikasi

Pastikan Python sudah terpasang.

Inisialisasi database:

```bash
python -m scripts.init_db
```

Jalankan aplikasi:

```bash
python main.py
```

Database SQLite akan disimpan di `data/cashier.db`.

## Menjalankan Pengujian

Untuk menjalankan seluruh unit test:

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


## Struktur Proyek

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
|-- tests/
|   |-- test_cashier.py
|-- utils/
|   |-- validators.py
|-- main.py
|-- README.md


## Weekly Progress

| Minggu | Materi | Status |
|---|---|---|
| 01-08 | Materi dan checkpoint sebelumnya | Selesai |
| 09 | Database Persistence menggunakan SQLite | Selesai |
| 10 | CLI Application | Selesai |
| 11 | Cart, Order, dan Transaction Processing | Selesai |
| 12 | Validation, Error Handling, Debugging & Testing | Selesai |

## Teknologi

- Python
- SQLite
- Git dan GitHub