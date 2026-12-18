from dataclasses import dataclass
from datetime import date


@dataclass
class Batch:
    batch_id: str
    sku: str
    entry_date: date      # tanggal masuk gudang
    exp_date: date        # tanggal kedaluwarsa
    qty: int              # jumlah stok (dus)
    product: str = ""

    def to_dict(self) -> dict:
        return {"batch_id": self.batch_id, "sku": self.sku, "product": self.product,
                "entry_date": self.entry_date.isoformat(),
                "exp_date": self.exp_date.isoformat(), "qty": self.qty}

    @classmethod
    def from_dict(cls, d: dict) -> "Batch":
        return cls(batch_id=d["batch_id"], sku=d["sku"], product=d.get("product", ""),
                   entry_date=date.fromisoformat(d["entry_date"]),
                   exp_date=date.fromisoformat(d["exp_date"]), qty=int(d["qty"]))


@dataclass
class Allocation:
    batch_id: str
    entry_date: date
    exp_date: date
    taken: int            # jumlah yang diambil dari batch ini
    remaining: int        # sisa di batch setelah pemotongan
