class ShortTermMemory:

    def __init__(self):
        self.conversation = []

    def add(self, role, message):
        self.conversation.append({
            "role": role,
            "message": message
        })

    def history(self):
        return self.conversation

    def clear(self):
        self.conversation.clear()