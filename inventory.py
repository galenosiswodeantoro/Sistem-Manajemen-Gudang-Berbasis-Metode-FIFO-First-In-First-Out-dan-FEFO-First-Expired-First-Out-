import json
import os
import shutil
from typing import List

from .models import Batch


def load_inventory(path: str, seed_path: str = None) -> List[Batch]:
    """Baca stok dari JSON. Jika file belum ada, salin dari file seed."""
    if not os.path.exists(path):
        if seed_path and os.path.exists(seed_path):
            shutil.copyfile(seed_path, path)
        else:
            raise FileNotFoundError(f"File inventory tidak ditemukan: {path}")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return [Batch.from_dict(d) for d in data["batches"]]


def save_inventory(path: str, batches: List[Batch]) -> int:
    """[Simpan & Hapus Batch Kosong] Hapus batch qty=0 lalu tulis ke JSON.
    Return jumlah batch yang dihapus."""
    kept = [b for b in batches if b.qty > 0]
    removed = len(batches) - len(kept)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"batches": [b.to_dict() for b in kept]}, f, indent=2, ensure_ascii=False)
    return removed
