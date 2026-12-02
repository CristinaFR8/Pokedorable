class Move:
    def __init__(self, name, type, accuracy, power):
        self.name = name
        self.type = type
        self.accuracy = accuracy
        self.power = power

    def to_dict(self):
        return {
            "name": self.name,
            "type": self.type,
            "accuracy": self.accuracy,
            "power": self.power
        }

    @staticmethod
    def from_dict(data):
        return Move(
            data["name"],
            data["type"],
            data["accuracy"],
            data["power"]
        )