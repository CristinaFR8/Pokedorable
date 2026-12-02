from app.models.movimiento import Move


class Pokemon:
    def __init__(self, id, name, height, weight, stats, sprites, types, moves):
        self.id = id
        self.name = name
        self.height = height
        self.weight = weight
        self.stats = stats
        self.sprites = sprites
        self.types = types
        self.moves = moves

    def classify_weight(self):
        if self.weight < 20:
            return "Ligero"
        elif self.weight <= 60:
            return "Medio"
        else:
            return "Pesado"

    def total_stats(self):
        total = 0

        for stat in self.stats:
            total += stat["value"]

        return total

    def max_hp(self):
        for stat in self.stats:
            if stat["name"] == "hp":
                return stat["value"]

        return 0

    def to_dict(self):
        moves = []

        for move in self.moves:
            moves.append(move.to_dict())

        return {
            "id": self.id,
            "name": self.name,
            "height": self.height,
            "weight": self.weight,
            "stats": self.stats,
            "sprites": self.sprites,
            "types": self.types,
            "moves": moves,
            "max_hp": self.max_hp()
        }

    @staticmethod
    def from_dict(data):
        moves = []

        for move in data["moves"]:
            moves.append(Move.from_dict(move))

        return Pokemon(
            data["id"],
            data["name"],
            data["height"],
            data["weight"],
            data["stats"],
            data["sprites"],
            data["types"],
            moves
        )