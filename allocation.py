from typing import List

from .models import Batch, Allocation

METHODS = ("FIFO", "FEFO")


class InsufficientStockError(Exception):
    """Stok SKU tidak mencukupi untuk memenuhi permintaan."""


def normalize_method(method: str) -> str:
    m = (method or "").strip().upper()
    if m not in METHODS:
        raise ValueError(f"Metode tidak dikenal: '{method}'. Pilih salah satu: {', '.join(METHODS)}.")
    return m


def sort_batches(batches: List[Batch], method: str) -> List[Batch]:
    """[Pilih Metode Pengeluaran?]
    FIFO -> urutkan tanggal masuk terlama
    FEFO -> urutkan kedaluwarsa terdekat
    """
    m = normalize_method(method)
    if m == "FIFO":
        return sorted(batches, key=lambda b: (b.entry_date, b.exp_date, b.batch_id))
    return sorted(batches, key=lambda b: (b.exp_date, b.entry_date, b.batch_id))


def allocate(batches: List[Batch], qty: int, method: str) -> List[Allocation]:
    """[Potong Stok Batch Berurutan] Potong stok (in-place) mengikuti urutan metode."""
    if qty <= 0:
        raise ValueError("Qty harus lebih dari 0.")
    if sum(b.qty for b in batches) < qty:
        raise InsufficientStockError(
            f"Stok tidak cukup: diminta {qty}, tersedia {sum(b.qty for b in batches)}.")
    needed, result = qty, []
    for b in sort_batches(batches, method):
        if needed == 0:
            break
        take = min(b.qty, needed)
        if take <= 0:
            continue
        b.qty -= take
        needed -= take
        result.append(Allocation(b.batch_id, b.entry_date, b.exp_date, take, b.qty))
    return result
