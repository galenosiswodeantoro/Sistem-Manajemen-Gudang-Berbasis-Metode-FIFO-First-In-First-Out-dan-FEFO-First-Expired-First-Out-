"""SmartStock CLI.
Contoh:
  python main.py --compare                     # bandingkan FIFO vs FEFO (tidak menyimpan)
  python main.py --method FEFO --qty 60        # proses nyata, stok di JSON berkurang
  python main.py --reset                       # kembalikan data awal
"""
import argparse
import os
import shutil
import sys
from datetime import date

from smartstock import process_request, compare_methods, InsufficientStockError
from smartstock.report import print_result, print_comparison

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "inventory.json")
SEED = os.path.join(BASE, "data", "inventory_seed.json")


def main():
    ap = argparse.ArgumentParser(description="SmartStock: pengeluaran barang FIFO vs FEFO")
    ap.add_argument("--sku", default="SUSU-UHT")
    ap.add_argument("--qty", type=int, default=60, help="jumlah dus yang diminta")
    ap.add_argument("--method", default="FEFO", help="FIFO atau FEFO")
    ap.add_argument("--date", default=date.today().isoformat(),
                    help="tanggal pesanan YYYY-MM-DD (skenario: 2026-12-18)")
    ap.add_argument("--data", default=DATA, help="file inventory JSON")
    ap.add_argument("--compare", action="store_true", help="bandingkan FIFO vs FEFO tanpa menyimpan")
    ap.add_argument("--dry-run", action="store_true", help="simulasi, jangan simpan ke JSON")
    ap.add_argument("--reset", action="store_true", help="kembalikan inventory ke data awal")
    a = ap.parse_args()

    if a.reset:
        shutil.copyfile(SEED, a.data)
        print("Inventory dikembalikan ke data awal.")
        return 0

    today = date.fromisoformat(a.date)
    try:
        if a.compare:
            print_comparison(compare_methods(a.sku, a.qty, a.data, SEED), today)
        else:
            res = process_request(a.sku, a.qty, a.method, a.data, SEED, save=not a.dry_run)
            print_result(res, today)
            print("\n(simulasi: data tidak disimpan)" if a.dry_run else "\nData inventory.json diperbarui.")
    except InsufficientStockError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"INPUT TIDAK VALID: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
