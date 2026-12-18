import json, os, shutil, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from smartstock import process_request, compare_methods, InsufficientStockError
from smartstock.allocation import allocate, sort_batches
from smartstock.flow import at_risk_units
from smartstock.inventory import load_inventory

SEED = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "data", "inventory_seed.json")
TODAY = date(2026, 12, 18)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "inv.json")
        shutil.copyfile(SEED, self.path)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def taken(self, res):
        return {a.batch_id: a.taken for a in res.allocations}

    def remaining(self, res):
        return {b.batch_id: b.qty for b in res.remaining}


class TestScenario(Base):
    def test_fifo(self):
        r = process_request("SUSU-UHT", 60, "FIFO", self.path, save=False)
        self.assertEqual(self.taken(r), {"B001": 50, "B002": 10})
        self.assertEqual(self.remaining(r), {"B002": 30})
        self.assertEqual(at_risk_units(r, TODAY), 30)

    def test_fefo(self):
        r = process_request("SUSU-UHT", 60, "FEFO", self.path, save=False)
        self.assertEqual(self.taken(r), {"B002": 40, "B001": 20})
        self.assertEqual(self.remaining(r), {"B001": 30})
        self.assertEqual(at_risk_units(r, TODAY), 0)

    def test_compare(self):
        res = compare_methods("SUSU-UHT", 60, self.path)
        self.assertEqual(at_risk_units(res["FIFO"], TODAY), 30)
        self.assertEqual(at_risk_units(res["FEFO"], TODAY), 0)

    def test_sort_order(self):
        b = load_inventory(self.path)
        self.assertEqual([x.batch_id for x in sort_batches(b, "FIFO")], ["B001", "B002"])
        self.assertEqual([x.batch_id for x in sort_batches(b, "FEFO")], ["B002", "B001"])


class TestFlow(Base):
    def test_insufficient_stock_rejected_and_unchanged(self):
        with self.assertRaises(InsufficientStockError):
            process_request("SUSU-UHT", 100, "FEFO", self.path)
        self.assertEqual(sum(b.qty for b in load_inventory(self.path)), 90)

    def test_unknown_sku(self):
        with self.assertRaises(InsufficientStockError):
            process_request("XXX", 1, "FIFO", self.path)

    def test_invalid_method_and_qty(self):
        with self.assertRaises(ValueError):
            process_request("SUSU-UHT", 10, "LIFO", self.path)
        with self.assertRaises(ValueError):
            allocate(load_inventory(self.path), 0, "FIFO")

    def test_save_updates_json_and_removes_empty_batch(self):
        r = process_request("SUSU-UHT", 40, "FEFO", self.path)  # B002 habis
        self.assertEqual(r.removed_batches, 1)
        with open(self.path) as f:
            ids = [b["batch_id"] for b in json.load(f)["batches"]]
        self.assertEqual(ids, ["B001"])

    def test_save_fefo_60(self):
        process_request("SUSU-UHT", 60, "FEFO", self.path)
        left = {b.batch_id: b.qty for b in load_inventory(self.path)}
        self.assertEqual(left, {"B001": 30})

    def test_dry_run_does_not_save(self):
        process_request("SUSU-UHT", 60, "FIFO", self.path, save=False)
        self.assertEqual(sum(b.qty for b in load_inventory(self.path)), 90)

    def test_method_case_insensitive(self):
        r = process_request("SUSU-UHT", 10, "fefo", self.path, save=False)
        self.assertEqual(r.method, "FEFO")


if __name__ == "__main__":
    unittest.main()
