from flask import Flask, render_template, request, abort
import json
from pathlib import Path

app = Flask(__name__)

JSON_PATH = Path("data/rickandmorty.json")


def cargar_datos():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["results"]


def enriquecer_personaje(character):
    personaje = character.copy()

    personaje["episode_count"] = len(personaje.get("episode", []))
    personaje["origin_name"] = "Desconocido"
    personaje["location_name"] = "Desconocido"

    if "origin" in personaje and "name" in personaje["origin"]:
        personaje["origin_name"] = personaje["origin"]["name"]

    if "location" in personaje and "name" in personaje["location"]:
        personaje["location_name"] = personaje["location"]["name"]

    if personaje.get("type"):
        personaje["type"] = personaje["type"]
    else:
        personaje["type"] = "Sin especificar"

    return personaje


@app.route("/")
def index():
    datos = cargar_datos()
    characters = []

    for c in datos:
        personaje = enriquecer_personaje(c)
        characters.append(personaje)

    destacados = sorted(characters, key=lambda c: c["episode_count"], reverse=True)[:6]

    total_species = set()
    total_alive = 0
    total_dead = 0

    for c in characters:
        if c.get("species"):
            total_species.add(c["species"])

        if c.get("status") == "Alive":
            total_alive += 1

        if c.get("status") == "Dead":
            total_dead += 1

    stats = {
        "total": len(characters),
        "species": len(total_species),
        "alive": total_alive,
        "dead": total_dead
    }

    return render_template("index.html", destacados=destacados, stats=stats)


@app.route("/personajes")
def personajes():
    datos = cargar_datos()
    characters = []

    for c in datos:
        personaje = enriquecer_personaje(c)
        characters.append(personaje)

    q = request.args.get("q", "").strip()
    species_selected = request.args.get("species", "").strip()
    order_selected = request.args.get("order", "asc").strip()

    species_set = set()
    for c in characters:
        if c.get("species"):
            species_set.add(c["species"])

    species_options = sorted(species_set)

    resultados = []

    for c in characters:
        cumple_nombre = True
        cumple_species = True

        if q:
            if q.lower() not in c["name"].lower():
                cumple_nombre = False

        if species_selected:
            if c["species"] != species_selected:
                cumple_species = False

        if cumple_nombre and cumple_species:
            resultados.append(c)

    if order_selected == "desc":
        resultados = sorted(resultados, key=lambda c: c["name"].lower(), reverse=True)
    else:
        resultados = sorted(resultados, key=lambda c: c["name"].lower())

    return render_template(
        "personajes.html",
        characters=resultados,
        total=len(resultados),
        q=q,
        species_options=species_options,
        species_selected=species_selected,
        order_selected=order_selected
    )


@app.route("/personaje/<int:character_id>")
def personaje_detalle(character_id):
    datos = cargar_datos()
    character = None

    for c in datos:
        personaje = enriquecer_personaje(c)
        if personaje["id"] == character_id:
            character = personaje

    if character is None:
        abort(404)

    return render_template("detalle.html", character=character)


@app.errorhandler(404)
def pagina_no_encontrada(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)