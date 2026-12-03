import random

from app.models.pokemon import Pokemon


class InvalidMove(Exception):
    pass


class BattleOver(Exception):
    pass


class Battle:
    def __init__(self, trainer, pokemon, rival):
        self.participants = [
            {
                "trainer": trainer,
                "pokemon": pokemon
            },
            {
                "trainer": "CPU",
                "pokemon": rival
            }
        ]

        self.turns = []
        self.winner = None

    def current_hp(self, participant: int) -> int:
        pokemon = self.participants[participant]["pokemon"]
        hp = pokemon.max_hp()

        for turn in self.turns:
            if turn["attacker"] != participant:
                hp -= turn["damage"]

        if hp < 0:
            hp = 0

        return hp

    def is_over(self) -> bool:
        return self.winner is not None

    def check_hit(self, move) -> bool:
        if move.accuracy is None:
            return True

        number = random.randint(1, 100)

        if number <= move.accuracy:
            return True
        else:
            return False

    def check_critical(self) -> bool:
        number = random.randint(1, 100)

        if number <= 10:
            return True
        else:
            return False

    def check_effectiveness(self, move, defender) -> bool:
        advantages = {
            "fire": ["grass", "ice", "bug", "steel"],
            "water": ["fire", "ground", "rock"],
            "grass": ["water", "ground", "rock"],
            "electric": ["water", "flying"],
            "ice": ["grass", "ground", "flying", "dragon"],
            "fighting": ["normal", "ice", "rock", "dark", "steel"],
            "poison": ["grass", "fairy"],
            "ground": ["fire", "electric", "poison", "rock", "steel"],
            "flying": ["grass", "fighting", "bug"],
            "psychic": ["fighting", "poison"],
            "bug": ["grass", "psychic", "dark"],
            "rock": ["fire", "ice", "flying", "bug"],
            "ghost": ["psychic", "ghost"],
            "dragon": ["dragon"],
            "dark": ["psychic", "ghost"],
            "steel": ["ice", "rock", "fairy"],
            "fairy": ["fighting", "dragon", "dark"]
        }

        pokemon = self.participants[defender]["pokemon"]

        for pokemon_type in pokemon.types:
            if pokemon_type in advantages.get(move.type, []):
                return True

        return False

    def calculate_damage(self, defender, hit, critical, effective) -> int:
        if not hit:
            return 0

        pokemon = self.participants[defender]["pokemon"]
        max_hp = pokemon.max_hp()

        percentage = random.randint(15, 30)
        damage = int(max_hp * percentage / 100)

        if critical:
            damage = int(damage * 1.5)

        if effective:
            damage = int(damage * 1.5)

        return damage

    def register_turn(self, attacker, move) -> None:
        if attacker == 0:
            defender = 1
        else:
            defender = 0

        hit = self.check_hit(move)
        critical = False
        effective = False

        if hit:
            critical = self.check_critical()
            effective = self.check_effectiveness(move, defender)

        damage = self.calculate_damage(
            defender, hit, critical, effective
        )

        remaining_hp = self.current_hp(defender) - damage

        if remaining_hp < 0:
            remaining_hp = 0

        turn = {
            "number": len(self.turns) + 1,
            "attacker": attacker,
            "move": move.name,
            "hit": hit,
            "damage": damage,
            "remaining_hp": remaining_hp,
            "critical": critical,
            "effective": effective
        }

        self.turns.append(turn)

        if remaining_hp == 0:
            self.winner = attacker

    def attack(self, move_name: str) -> None:
        if self.is_over():
            raise BattleOver("La batalla ya ha terminado.")

        pokemon = self.participants[0]["pokemon"]
        rival = self.participants[1]["pokemon"]

        selected_move = None

        for move in pokemon.moves:
            if move.name == move_name:
                selected_move = move
                break

        if selected_move is None:
            raise InvalidMove("El ataque no es válido.")

        self.register_turn(0, selected_move)

        if not self.is_over():
            rival_move = random.choice(rival.moves)
            self.register_turn(1, rival_move)

    def log(self) -> list[str]:
        messages = []

        for turn in self.turns:
            attacker = turn["attacker"]
            pokemon = self.participants[attacker]["pokemon"]

            if turn["hit"]:
                message = f"{pokemon.name} ha utilizado {turn['move']} y ha causado {turn['damage']} PS de daño."

                if turn.get("critical", False):
                    message += " ¡Golpe crítico!"

                if turn.get("effective", False):
                    message += " ¡Es supereficaz!"

            else:
                message = f"{pokemon.name} ha utilizado {turn['move']}, pero ha fallado."

            messages.append(message)

        return messages

    def to_dict(self):
        participants = []

        for participant in self.participants:
            participants.append({
                "trainer": participant["trainer"],
                "pokemon": participant["pokemon"].to_dict()
            })

        return {
            "participants": participants,
            "turns": self.turns,
            "winner": self.winner
        }

    @staticmethod
    def from_dict(data):
        trainer = data["participants"][0]["trainer"]

        pokemon = Pokemon.from_dict(data["participants"][0]["pokemon"])
        rival = Pokemon.from_dict(data["participants"][1]["pokemon"])

        battle = Battle(trainer, pokemon, rival)

        battle.turns = data["turns"]
        battle.winner = data["winner"]

        return battle