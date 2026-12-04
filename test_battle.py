from app.models.battle import Battle
from app.services.pokemon_service import obtener_pokemon_por_nombre

pokemon = obtener_pokemon_por_nombre("minccino")
rival = obtener_pokemon_por_nombre("litwick")

battle = Battle("Cris", pokemon, rival)

for move in pokemon.moves:
    if move.name == "tidy-up":
        movimiento = move
        break

for i in range(8):
    battle.register_turn(0, movimiento)

    print(f"Uso {i + 1}: nivel de ataque {battle.attack_level(0)}")

assert battle.attack_level(0) == 6

print("Prueba superada correctamente.")

datos = battle.to_dict()

battle_recuperada = Battle.from_dict(datos)

assert battle_recuperada.attack_level(0) == 6
assert battle_recuperada.turns == battle.turns

print("Prueba de persistencia superada correctamente.")

cutiefly = obtener_pokemon_por_nombre("cutiefly")

battle = Battle("Cris", pokemon, cutiefly)

for move in pokemon.moves:
    if move.name == "wake-up-slap":
        movimiento = move
        break

efectividad = battle.check_effectiveness(movimiento, 1)

print(f"Efectividad: {efectividad}")

assert efectividad == 0.25

print("Prueba de doble resistencia superada correctamente.")