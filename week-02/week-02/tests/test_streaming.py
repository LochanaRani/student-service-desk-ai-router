import asyncio
import unittest
from src.streaming import collect_stream


class StreamingTests(unittest.TestCase):
    def test_three_chunks_are_combined(self):
        result = asyncio.run(collect_stream(["Hello", " ", "world!"]))
        self.assertEqual(result["text"], "Hello world!")
        self.assertTrue(result["complete"])

    def test_interrupted_stream_is_reported(self):
        result = asyncio.run(collect_stream(["part-1", "part-2", "part-3"], interrupt_after=2))
        self.assertEqual(result["text"], "part-1part-2")
        self.assertFalse(result["complete"])
        self.assertEqual(result["error"], "Stream interrupted")

    def test_empty_stream(self):
        result = asyncio.run(collect_stream([]))
        self.assertEqual(result["text"], "")
        self.assertTrue(result["complete"])


if __name__ == "__main__":
    unittest.main()
