from datetime import datetime

from flask import Blueprint, render_template, request, redirect, url_for, session

from app.models.battle import Battle, InvalidMove, BattleOver
from app.models.pokemon import Pokemon
from app.routes.decorators import require_entrenador
from app.services.pokemon_service import (
    obtener_pokemon_por_id,
    obtener_pokemon_por_nombre,
    obtener_pokemon_rival,
    obtener_ataques_aleatorios,
    traducir_ataques,
    obtener_datos_pokedex,
    obtener_datos_detalle_pokemon
)


battle_bp = Blueprint("battle", __name__)

proyecto = "Pokédorable"
nombre = "Cristina Fernández"
anio = datetime.now().year


@battle_bp.route("/pokemons", methods=["GET", "POST"])
@require_entrenador
def listado_pokemons():
    error = None

    if request.method == "POST":
        nombre_pokemon = request.form.get("pokemon", "")
        pokemon = obtener_pokemon_por_nombre(nombre_pokemon)

        if pokemon is None:
            error = "Ese Pokémon no existe en la Pokédex."
        else:
            session["pokemon"] = pokemon.id
            session.pop("battle", None)

            return redirect(url_for("battle.batalla"))

    nombre_filtro = request.args.get("nombre", "")
    tipo_filtro = request.args.get("tipo", "")

    pokemons_filtrados, tipos_pokemons, tipos_disponibles = obtener_datos_pokedex(
        nombre_filtro,
        tipo_filtro
    )

    pokemon_actual = obtener_pokemon_por_id(session.get("pokemon"))

    return render_template(
        "pokemons.html",
        proyecto=proyecto,
        nombre=nombre,
        anio=anio,
        pokemons=pokemons_filtrados,
        tipos_pokemons=tipos_pokemons,
        tipos_disponibles=tipos_disponibles,
        trainer=session.get("trainer"),
        error=error,
        pokemon_seleccionado=(
            pokemon_actual.name if pokemon_actual else ""
        ),
        nombre_filtro=nombre_filtro,
        tipo_filtro=tipo_filtro
    )


@battle_bp.route("/battle", methods=["GET", "POST"])
@require_entrenador
def batalla():
    pokemon_id = session.get("pokemon")
    pokemon = obtener_pokemon_por_id(pokemon_id)

    if pokemon is None:
        return redirect(url_for("battle.listado_pokemons"))

    # Crear una batalla si no existe en la sesión
    if session.get("battle") is None:
        rival = obtener_pokemon_rival(pokemon.id)

        if rival is None:
            return redirect(url_for("battle.listado_pokemons"))

        # Crear copias para no modificar los Pokémon originales
        pokemon = Pokemon.from_dict(pokemon.to_dict())
        rival = Pokemon.from_dict(rival.to_dict())

        # Seleccionar cuatro movimientos para cada Pokémon
        pokemon.moves = obtener_ataques_aleatorios(pokemon)
        rival.moves = obtener_ataques_aleatorios(rival)

        # Crear y guardar la batalla
        battle = Battle(session.get("trainer"), pokemon, rival)

        session["battle"] = battle.to_dict()

    else:
        # Recuperar la batalla guardada
        battle = Battle.from_dict(session["battle"])

    error = None

    # Ejecutar el ataque seleccionado por el entrenador
    if request.method == "POST":
        move_name = request.form.get("move", "")

        try:
            battle.attack(move_name)

            # Guardar el estado actualizado de la batalla
            session["battle"] = battle.to_dict()

            # Evitar que se repita el ataque al recargar
            return redirect(url_for("battle.batalla"))

        except InvalidMove as e:
            error = str(e)

        except BattleOver as e:
            error = str(e)

    # Obtener los participantes de la batalla
    pokemon = battle.participants[0]["pokemon"]
    rival = battle.participants[1]["pokemon"]

    ataques_traducidos = traducir_ataques(pokemon.moves)

    return render_template(
        "batalla.html",
        proyecto=proyecto,
        nombre=nombre,
        anio=anio,
        pokemon_elegido=pokemon,
        rival=rival,
        pokemon_rival=rival,
        ataques_traducidos=ataques_traducidos,
        trainer=session.get("trainer"),
        battle=battle,
        error=error
    )


@battle_bp.route("/pokemons/<int:id>/")
@require_entrenador
def detalle_pokemon(id):
    (
        pokemon,
        tipos_traducidos,
        estadisticas_traducidas,
        ataques_traducidos
    ) = obtener_datos_detalle_pokemon(id)

    if pokemon is None:
        return "Pokémon no encontrado", 404

    return render_template(
        "pokemon.html",
        proyecto=proyecto,
        nombre=nombre,
        anio=anio,
        pokemon=pokemon,
        tipos_traducidos=tipos_traducidos,
        estadisticas_traducidas=estadisticas_traducidas,
        ataques_traducidos=ataques_traducidos,
        clasificacion_peso=pokemon.classify_weight(),
        total_estadisticas=pokemon.total_stats(),
        trainer=session.get("trainer")
    )