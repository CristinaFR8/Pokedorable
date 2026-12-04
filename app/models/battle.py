import random

from app.models.pokemon import Pokemon


class InvalidMove(Exception):
    pass


class BattleOver(Exception):
    pass


class Battle:
    MOVE_EFFECTS = {
        "tidy-up": 1
    }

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

    def check_effectiveness(self, move, defender) -> float:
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

        resistances = {
            "normal": ["rock", "steel"],
            "fire": ["fire", "water", "rock", "dragon"],
            "water": ["water", "grass", "dragon"],
            "grass": ["fire", "grass", "poison", "flying", "bug", "dragon", "steel"],
            "electric": ["electric", "grass", "dragon"],
            "ice": ["fire", "water", "ice", "steel"],
            "fighting": ["poison", "flying", "psychic", "bug", "fairy"],
            "poison": ["poison", "ground", "rock", "ghost"],
            "ground": ["grass", "bug"],
            "flying": ["electric", "rock", "steel"],
            "psychic": ["psychic", "steel"],
            "bug": ["fire", "fighting", "poison", "flying", "ghost", "steel", "fairy"],
            "rock": ["fighting", "ground", "steel"],
            "ghost": ["dark"],
            "dragon": ["steel"],
            "dark": ["fighting", "dark", "fairy"],
            "steel": ["fire", "water", "electric", "steel"],
            "fairy": ["fire", "poison", "steel"]
        }

        immunities = {
            "normal": ["ghost"],
            "fighting": ["ghost"],
            "poison": ["steel"],
            "ground": ["flying"],
            "electric": ["ground"],
            "psychic": ["dark"],
            "ghost": ["normal"],
            "dragon": ["fairy"]
        }

        pokemon = self.participants[defender]["pokemon"]
        effectiveness = 1

        for pokemon_type in pokemon.types:
            if pokemon_type in immunities.get(move.type, []):
                return 0

            if pokemon_type in advantages.get(move.type, []):
                effectiveness *= 2

            elif pokemon_type in resistances.get(move.type, []):
                effectiveness *= 0.5

        return effectiveness

    def can_damage(self, move, defender) -> bool:
        return (
            move.power is not None
            and move.power > 0
            and move.accuracy != 0
            and self.check_effectiveness(move, defender) > 0
        )

    def check_stab(self, attacker, move) -> bool:
        pokemon = self.participants[attacker]["pokemon"]
        return move.type in pokemon.types

    def attack_level(self, participant) -> int:
        level = 0

        for turn in self.turns:
            if turn["attacker"] == participant:
                level += turn.get("attack_boost", 0)

        return min(level, 6)

    def calculate_damage(
        self, attacker, defender, move,
        hit, critical, effectiveness, stab
    ) -> int:
        if not hit or not move.power or effectiveness == 0:
            return 0

        pokemon = self.participants[defender]["pokemon"]
        max_hp = pokemon.max_hp()

        percentage = random.randint(15, 30)
        damage = max_hp * percentage / 100

        damage *= move.power / 100
        damage *= effectiveness

        if critical:
            damage *= 1.5

        if stab:
            damage *= 1.5

        damage *= 1 + self.attack_level(attacker) / 2

        return max(1, int(damage))

    def register_turn(self, attacker, move) -> None:
        if attacker == 0:
            defender = 1
        else:
            defender = 0

        hit = self.check_hit(move)
        critical = False
        effectiveness = 1
        stab = False
        attack_boost = 0
        damage = 0
        status = not move.power

        if hit:
            if status:
                boost = self.MOVE_EFFECTS.get(move.name, 0)

                attack_boost = min(
                    boost, 6 - self.attack_level(attacker)
                )

            else:
                effectiveness = self.check_effectiveness(
                    move, defender
                )

                if effectiveness > 0:
                    critical = self.check_critical()
                    stab = self.check_stab(attacker, move)

                damage = self.calculate_damage(
                    attacker, defender, move,
                    hit, critical, effectiveness, stab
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
            "effective": effectiveness > 1,
            "effectiveness": effectiveness,
            "stab": stab,
            "status": status,
            "attack_boost": attack_boost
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

            message = f"{pokemon.name} ha utilizado {turn['move']}"

            if not turn["hit"]:
                message += ", pero ha fallado."

            elif turn.get("status", False):
                message += "."

                if turn.get("attack_boost", 0) > 0:
                    message += " ¡Ha aumentado su ataque!"
                else:
                    message += " No ha producido ningún efecto adicional."

            elif turn.get("effectiveness", 1) == 0:
                message += ", pero el rival es inmune."

            else:
                message += f" y ha causado {turn['damage']} PS de daño."

                if turn.get("critical", False):
                    message += " ¡Golpe crítico!"

                if turn.get("effective", False):
                    message += " ¡Es supereficaz!"

                elif turn.get("effectiveness", 1) < 1:
                    message += " No es muy eficaz."

                if turn.get("stab", False):
                    message += " ¡Bonificación por tipo!"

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