# web/app_web.py


import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from flask import Flask, render_template, request
import osmnx as ox
from agent.osm_data import cargar_grafo
from agent.search_agent import buscar_ruta_dijkstra

app = Flask(__name__)

G = cargar_grafo()

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    map_html = None
    if request.method == "POST":
        origen = request.form["origin"]
        destino = request.form["destination"]
        # Buscar nodos más cercanos a los puntos ingresados
        try:
            # Convertir a float si se ingresan coordenadas
            if "," in origen and "," in destino:
                lat_o, lon_o = map(float, origen.split(","))
                lat_d, lon_d = map(float, destino.split(","))
                nodo_origen = ox.distance.nearest_nodes(G, lon_o, lat_o)
                nodo_destino = ox.distance.nearest_nodes(G, lon_d, lat_d)
            else:
                # Si se ingresa el id del nodo
                nodo_origen = int(origen)
                nodo_destino = int(destino)
            ruta = buscar_ruta_dijkstra(G, nodo_origen, nodo_destino)
            result = f"Ruta óptima entre {nodo_origen} y {nodo_destino} ({len(ruta)} pasos)"

            import folium
            puntos = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in ruta]
            m = folium.Map(location=puntos[0], zoom_start=15)
            folium.Marker(puntos[0], popup="Origen", icon=folium.Icon(color='green')).add_to(m)
            folium.Marker(puntos[-1], popup="Destino", icon=folium.Icon(color='red')).add_to(m)
            folium.PolyLine(puntos, color="blue", weight=5, opacity=0.7).add_to(m)
            map_html = m._repr_html_()
        except Exception as e:
            result = f"Error: {e}"
    return render_template("index.html", result=result, map_html=map_html)

if __name__ == "__main__":
    app.run(debug=True)
