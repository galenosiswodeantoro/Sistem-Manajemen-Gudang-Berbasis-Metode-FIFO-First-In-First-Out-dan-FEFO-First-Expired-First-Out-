from datetime import date

from .flow import PickResult, at_risk_units, RISK_DAYS


def fmt(d: date) -> str:
    return d.strftime("%d-%m-%Y")


def print_result(res: PickResult, today: date) -> None:
    """[Cetak Rincian Pengambilan]"""
    print(f"\n=== RINCIAN PENGAMBILAN: {res.sku} | {res.qty} dus | Metode {res.method} ===")
    head = f"{'Batch':<8}{'Tgl Masuk':>12}{'Kedaluwarsa':>14}{'Diambil':>9}{'Sisa':>7}"
    print(head)
    print("-" * len(head))
    for a in res.allocations:
        print(f"{a.batch_id:<8}{fmt(a.entry_date):>12}{fmt(a.exp_date):>14}{a.taken:>9}{a.remaining:>7}")
    print("-" * len(head))
    print(f"Total diambil: {sum(a.taken for a in res.allocations)} dus")
    print("\nSisa stok di gudang:")
    if not res.remaining:
        print("  (kosong)")
    for b in res.remaining:
        left = (b.exp_date - today).days
        flag = "  <-- RISIKO DEAD STOCK" if left < RISK_DAYS else ""
        print(f"  {b.batch_id}: {b.qty} dus, kedaluwarsa {fmt(b.exp_date)} ({left} hari lagi){flag}")
    if res.removed_batches:
        print(f"\n{res.removed_batches} batch kosong dihapus dari data.")


def print_comparison(results: dict, today: date) -> None:
    for m in ("FIFO", "FEFO"):
        print_result(results[m], today)
    risk = {m: at_risk_units(r, today) for m, r in results.items()}
    print("\n=== PERBANDINGAN DAMPAK ===")
    for m in ("FIFO", "FEFO"):
        print(f"{m}: stok berisiko kedaluwarsa (< {RISK_DAYS} hari) = {risk[m]} dus")
    if risk["FEFO"] <= risk["FIFO"]:
        print(f"\nREKOMENDASI: FEFO. Stok berisiko dead stock turun dari "
              f"{risk['FIFO']} dus (FIFO) menjadi {risk['FEFO']} dus (FEFO).")
    else:
        print("\nREKOMENDASI: FIFO (stok berisiko lebih sedikit).")
