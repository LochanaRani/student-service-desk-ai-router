import unittest
from src.conversations import ConversationStore


class ConversationTests(unittest.TestCase):
    def test_two_conversations_remain_separate(self):
        store = ConversationStore()
        first = store.get("user-a")
        second = store.get("user-b")
        first.add("user", "private A")
        second.add("user", "private B")
        self.assertEqual([m["content"] for m in first.messages], ["private A"])
        self.assertEqual([m["content"] for m in second.messages], ["private B"])
        self.assertIsNot(first.messages, second.messages)

    def test_retrieving_same_conversation_preserves_history(self):
        store = ConversationStore()
        store.get("session").add("user", "hello")
        self.assertEqual(len(store.get("session").messages), 1)


if __name__ == "__main__":
    unittest.main()
