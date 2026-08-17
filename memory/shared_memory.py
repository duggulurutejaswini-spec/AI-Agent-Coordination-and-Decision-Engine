class SharedMemory:

    def __init__(self):
        self.memory = {}

    def save(self, key, value):
        self.memory[key] = value

    def get(self, key):
        return self.memory.get(key)

    def clear(self):
        self.memory.clear()

    def get_all(self):
        return self.memory

    def delete(self, key):
        print("🔥 SharedMemory.delete() CALLED")
        if key in self.memory:
            del self.memory[key]
