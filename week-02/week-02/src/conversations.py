"""Per-conversation message storage; no global shared history."""
from dataclasses import dataclass, field


@dataclass
class Conversation:
    conversation_id: str
    messages: list[dict] = field(default_factory=list)

    def add(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})


class ConversationStore:
    def __init__(self):
        self._conversations: dict[str, Conversation] = {}

    def get(self, conversation_id: str) -> Conversation:
        if conversation_id not in self._conversations:
            self._conversations[conversation_id] = Conversation(conversation_id)
        return self._conversations[conversation_id]
