# SmartStock

![Tests](../../actions/workflows/tests.yml/badge.svg)

Simulasi **pengeluaran barang gudang** dengan metode **FIFO** (First In First Out) dan
**FEFO** (First Expired First Out), studi kasus **PT Segar Makmur** (distributor susu & makanan).
Program mengalokasikan stok per batch, memperbarui data JSON, dan menunjukkan risiko
*dead stock* (barang kedaluwarsa) dari tiap metode.

## Alur Program
```mermaid
flowchart TD
    A([Input SKU, Qty, & Metode]) --> B{Stok SKU Mencukupi?}
    B -- Tidak --> C([Tolak Permintaan - Error])
    B -- Ya --> D{Pilih Metode Pengeluaran?}
    D -- FIFO --> E[Urutkan Tanggal Masuk Terlama]
    D -- FEFO --> F[Urutkan Kedaluwarsa Terdekat]
    E --> G[Potong Stok Batch Berurutan]
    F --> G
    G --> H[(Simpan & Hapus Batch Kosong)]
    H --> I([Cetak Rincian Pengambilan])
```
Implementasi alur: `smartstock/flow.py` (`process_request`).

## Studi Kasus
SKU `SUSU-UHT` (Susu UHT Full Cream 1L), pesanan 60 dus pada 18 Desember 2026:

| Batch | Tgl Masuk | Kedaluwarsa | Stok |
|---|---|---|---|
| B001 | 01-12-2026 | 15-05-2027 | 50 dus |
| B002 | 10-12-2026 | 20-01-2027 | 40 dus |

| Metode | Alokasi | Sisa di gudang | Risiko |
|---|---|---|---|
| FIFO | B001 50 + B002 10 | B002 30 dus (exp 20 Jan 2027) | 30 dus berisiko dead stock |
| **FEFO** | B002 40 + B001 20 | B001 30 dus (exp 15 Mei 2027) | Aman |

**Rekomendasi: FEFO** untuk produk pangan.

## Struktur
```
smartstock/
  models.py       # Batch, Allocation
  allocation.py   # sort_batches (FIFO/FEFO), allocate, InsufficientStockError
  inventory.py    # baca/tulis JSON, hapus batch kosong
  flow.py         # process_request (sesuai flowchart), compare_methods
  report.py       # cetak rincian & perbandingan
data/inventory_seed.json   # data awal skenario
tests/                     # unit test
main.py                    # CLI
.github/workflows/tests.yml  # CI
```

## Cara Pakai
```bash
python3 main.py --compare --date 2026-12-18      # bandingkan FIFO vs FEFO (tidak menyimpan)
python3 main.py --method FEFO --qty 60 --date 2026-12-18   # proses nyata, JSON diperbarui
python3 main.py --method FIFO --qty 60 --dry-run # simulasi satu metode
python3 main.py --reset                          # kembalikan data awal
python3 -m unittest discover tests -v            # jalankan test
```
`data/inventory.json` dibuat otomatis dari `inventory_seed.json` saat program pertama dijalankan.
Permintaan melebihi stok akan **ditolak** (error) dan data tidak berubah.

## Anggota Kelompok
Galeno Siswodeantoro

M. Naufal Afkar

M. Fadhil Ramadhan


## Lisensi
MIT
