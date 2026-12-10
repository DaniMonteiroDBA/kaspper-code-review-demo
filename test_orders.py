import unittest
from orders import list_orders, migrate_orders

DATA = [dict(id=3, tenant_id="A"), dict(id=2, tenant_id="B"), dict(id=1, tenant_id="A")]

class ContractTests(unittest.TestCase):
    def test_tenant_isolation(self):
        self.assertEqual([o["id"] for o in list_orders(DATA, "A")], [1, 3])
    def test_page_one(self):
        self.assertEqual([o["id"] for o in list_orders(DATA, "A", 1, 1)], [1])
    def test_page_two(self):
        self.assertEqual([o["id"] for o in list_orders(DATA, "A", 2, 1)], [3])
    def test_empty_tenant(self):
        self.assertEqual(list_orders(DATA, "Z"), [])
    def test_zero_page(self):
        with self.assertRaises(ValueError): list_orders(DATA, "A", 0)
    def test_negative_page(self):
        with self.assertRaises(ValueError): list_orders(DATA, "A", -1)
    def test_zero_size(self):
        with self.assertRaises(ValueError): list_orders(DATA, "A", 1, 0)
    def test_negative_size(self):
        with self.assertRaises(ValueError):
            list_orders(DATA, "A", page=1, page_size=-1)

    def test_sort_before_slicing_second_page(self):
        orders = [dict(id=order_id, tenant_id="A") for order_id in (5, 1, 4, 2, 3)]
        page = list_orders(orders, "A", page=2, page_size=2)
        self.assertEqual([order["id"] for order in page], [3, 4])

    def test_last_page_can_be_partial(self):
        orders = [dict(id=order_id, tenant_id="A") for order_id in (3, 1, 2)]
        page = list_orders(orders, "A", page=2, page_size=2)
        self.assertEqual([order["id"] for order in page], [3])

    def test_page_beyond_available_results_is_empty(self):
        orders = [dict(id=order_id, tenant_id="A") for order_id in (3, 1, 2)]
        self.assertEqual(list_orders(orders, "A", page=3, page_size=2), [])

    def test_migration_preserves_ids(self):
        self.assertEqual([o["id"] for o in migrate_orders(DATA)], [3, 2, 1])
    def test_migration_updates_version(self):
        updated=migrate_orders(DATA)
        self.assertEqual(len(updated), 3)
        self.assertTrue(all(o["schema_version"] == 2 for o in updated))
    def test_inputs_unchanged(self):
        before=[dict(o) for o in DATA]
        migrate_orders(DATA)
        self.assertEqual(DATA, before)

if __name__ == "__main__": unittest.main()
