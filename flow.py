"""Alur program, mengikuti flowchart:

Input SKU, Qty, Metode -> Stok SKU Mencukupi? -> (Tidak) Tolak / (Ya) Pilih Metode
-> Urutkan (FIFO: tgl masuk | FEFO: exp) -> Potong Stok Berurutan
-> Simpan & Hapus Batch Kosong -> Cetak Rincian Pengambilan
"""
import copy
from dataclasses import dataclass, field
from datetime import date
from typing import List

from .allocation import allocate, normalize_method, InsufficientStockError
from .inventory import load_inventory, save_inventory
from .models import Allocation, Batch

RISK_DAYS = 60  # batch sisa dengan umur < 60 hari dianggap berisiko dead stock


@dataclass
class PickResult:
    sku: str
    qty: int
    method: str
    allocations: List[Allocation]
    remaining: List[Batch]          # sisa batch SKU tsb (qty > 0)
    removed_batches: int = 0


def process_request(sku: str, qty: int, method: str, data_path: str,
                    seed_path: str = None, save: bool = True) -> PickResult:
    # [Input SKU, Qty, & Metode]
    method = normalize_method(method)
    batches = load_inventory(data_path, seed_path)
    sku_batches = [b for b in batches if b.sku == sku and b.qty > 0]

    # [Stok SKU Mencukupi?] Tidak -> [Tolak Permintaan (Error)]
    if not sku_batches:
        raise InsufficientStockError(f"SKU '{sku}' tidak ditemukan / stok kosong.")
    if sum(b.qty for b in sku_batches) < qty:
        raise InsufficientStockError(
            f"Stok SKU '{sku}' tidak cukup: diminta {qty}, tersedia "
            f"{sum(b.qty for b in sku_batches)}. Permintaan ditolak.")

    # [Urutkan ...] + [Potong Stok Batch Berurutan]
    allocations = allocate(sku_batches, qty, method)

    # [Simpan & Hapus Batch Kosong]
    removed = save_inventory(data_path, batches) if save else 0
    remaining = [b for b in sku_batches if b.qty > 0]
    return PickResult(sku, qty, method, allocations, remaining, removed)


def compare_methods(sku: str, qty: int, data_path: str, seed_path: str = None):
    """Jalankan FIFO & FEFO pada data yang sama tanpa menyimpan (simulasi)."""
    return {m: process_request(sku, qty, m, data_path, seed_path, save=False)
            for m in ("FIFO", "FEFO")}


def at_risk_units(result: PickResult, today: date, risk_days: int = RISK_DAYS) -> int:
    return sum(b.qty for b in result.remaining if (b.exp_date - today).days < risk_days)
