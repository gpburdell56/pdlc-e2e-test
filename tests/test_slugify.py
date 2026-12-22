import unittest
from textkit import slugify


class SlugifyTest(unittest.TestCase):
    def test_ac1_puts_letters_in_lower_case(self):
        self.assertEqual(slugify("Hello"), "hello")

    def test_ac1_keeps_letters_and_digits_in_order(self):
        self.assertEqual(slugify("7Up2Date"), "7up2date")
