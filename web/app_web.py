"""
Aplicación web en Flask: recibe un origen y un destino, ejecuta el algoritmo elegido
sobre el grafo vial de San Isidro y muestra la ruta en un mapa interactivo de Folium.
"""
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import folium
import osmnx as ox
from flask import Flask, render_template, request

from agent.osm_data import cargar_grafo
from agent.search_agent import ALGORITMOS
from config import DEBUG

NOMBRES = {"a_estrella": "A*", "dijkstra": "Dijkstra"}

app = Flask(__name__)

G = cargar_grafo()


def _nodo(texto):
    """Convierte 'latitud,longitud' en el nodo más cercano de la red, o toma el texto como ID de nodo."""
    if "," in texto:
        latitud, longitud = map(float, texto.split(","))
        return ox.distance.nearest_nodes(G, longitud, latitud)
    return int(texto)


def _mapa(ruta):
    puntos = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in ruta]
    mapa = folium.Map(location=puntos[0], zoom_start=15)
    folium.Marker(puntos[0], popup="Origen", icon=folium.Icon(color='green')).add_to(mapa)
    folium.Marker(puntos[-1], popup="Destino", icon=folium.Icon(color='red')).add_to(mapa)
    folium.PolyLine(puntos, color="blue", weight=5, opacity=0.7).add_to(mapa)
    return mapa._repr_html_()


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    map_html = None
    algoritmo = request.form.get("algorithm", "a_estrella")
    if request.method == "POST":
        origen = request.form.get("origin", "").strip()
        destino = request.form.get("destination", "").strip()
        try:
            if G is None:
                raise ValueError("No se pudo cargar el grafo vial.")
            if not origen or not destino:
                raise ValueError("Debes ingresar ambos puntos.")
            if algoritmo not in ALGORITMOS:
                raise ValueError("Algoritmo no reconocido.")
            resultado = ALGORITMOS[algoritmo](G, _nodo(origen), _nodo(destino))
            if resultado.encontrada:
                result = (f"Ruta óptima con {NOMBRES[algoritmo]}: {resultado.costo_m:,.0f} m, "
                          f"{len(resultado.ruta)} nodos en la ruta y "
                          f"{resultado.nodos_expandidos} nodos expandidos durante la búsqueda.")
                map_html = _mapa(resultado.ruta)
            else:
                result = "No existe una ruta entre los puntos indicados dentro de la red del distrito."
        except Exception as e:
            result = f"Error: {e}"
    return render_template("index.html", result=result, map_html=map_html,
                           algoritmo=algoritmo, nombres=NOMBRES)


if __name__ == "__main__":
    app.run(debug=DEBUG)
