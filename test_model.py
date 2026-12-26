from unittest import TestCase
from model import Store


class Tickets(TestCase):
    def setUp(self):
        self.s = Store(':memory:')

    def test_total(self):
        self.assertEqual(self.s.sale(2,[1,2,3]),1050)

    def test_sessions(self):
        self.s.sale(1,[2])
        self.s.sale(2,[2])
        self.assertEqual(self.s.occupied(1),{2})

    def test_atomic(self):
        self.s.sale(1,[5])
        with self.assertRaises(ValueError):
            self.s.sale(1,[1,5])
        self.assertEqual(self.s.occupied(1),{5})

    def test_bounds(self):
        for x in ([0],[33],[]):
            with self.assertRaises(ValueError):
                self.s.sale(1,x)

    def test_refund(self):
        self.s.sale(3,[1])
        self.s.refund(3,1)
        self.assertFalse(self.s.occupied(3))

    def test_no_ticket(self):
        with self.assertRaises(ValueError):
            self.s.refund(1,2)
