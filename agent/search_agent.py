import networkx as nx
import osmnx as ox
import logging
from functools import lru_cache
import math

logging.basicConfig(level=logging.INFO)


@lru_cache(maxsize=128)
def buscar_ruta_dijkstra(G, origen, destino):
    """Busca la ruta más corta usando Dijkstra."""
    try:
        if G is None:
            raise ValueError("El grafo no está cargado.")
        ruta = nx.shortest_path(G, origen, destino, weight="length")
        logging.info(f"Ruta Dijkstra encontrada: {ruta}")
        return ruta
    except Exception as e:
        logging.error(f"Error en Dijkstra: {e}")
        return None


def heuristica_euclidiana(u, v, G):
    """Calcula distancia euclidiana entre dos nodos del grafo."""
    x1, y1 = G.nodes[u]["x"], G.nodes[u]["y"]
    x2, y2 = G.nodes[v]["x"], G.nodes[v]["y"]
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


@lru_cache(maxsize=128)
def buscar_ruta_aestrella(G, origen, destino):
    """Busca la ruta más rápida usando A* con heurística euclidiana."""
    try:
        if G is None:
            raise ValueError("El grafo no está cargado.")
        ruta = nx.astar_path(
            G, origen, destino, heuristic=lambda u, v: heuristica_euclidiana(u, v, G), weight="length"
        )
        logging.info(f"Ruta A* encontrada: {ruta}")
        return ruta
    except Exception as e:
        logging.error(f"Error en A*: {e}")
        return None
