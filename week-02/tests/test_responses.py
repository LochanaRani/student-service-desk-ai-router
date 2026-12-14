import unittest
from src.providers import FakeProvider


class ResponseTests(unittest.TestCase):
    def test_valid_text_fixture(self):
        result = FakeProvider("Fixture response").send("hello")
        self.assertEqual(result.text, "Fixture response")

    def test_empty_text_fixture(self):
        result = FakeProvider("").send("hello")
        self.assertEqual(result.text, "")

    def test_exception_fixture(self):
        provider = FakeProvider(error=TimeoutError("fixture timeout"))
        with self.assertRaises(TimeoutError):
            provider.send("hello")

    def test_single_item_and_empty_input_boundary(self):
        self.assertEqual(FakeProvider("one").send("").text, "one")


if __name__ == "__main__":
    unittest.main()
