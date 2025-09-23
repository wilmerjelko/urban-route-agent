
# Este módulo lo hice para buscar rutas óptimas en el grafo vial usando Dijkstra y A*.
# Puedes probar con diferentes algoritmos si quieres experimentar.
import networkx as nx
import osmnx as ox

import logging
from functools import lru_cache
logging.basicConfig(level=logging.INFO)


@lru_cache(maxsize=128)
def buscar_ruta_dijkstra(G, origen, destino):
    """
    Busca la ruta más corta usando Dijkstra.
    Args:
        G (networkx.MultiDiGraph): Grafo dirigido.
        origen (int): Nodo de origen.
        destino (int): Nodo de destino.
    Returns:
        list: Lista de nodos que forman la ruta óptima, o None si falla.
    """
    try:
        if G is None:
            raise ValueError("El grafo no está cargado.")
        ruta = nx.shortest_path(G, origen, destino, weight='length')
        logging.info(f"Ruta Dijkstra encontrada: {ruta}")
        return ruta
    except Exception as e:
        logging.error(f"Error en Dijkstra: {e}")
        return None


@lru_cache(maxsize=128)
def buscar_ruta_aestrella(G, origen, destino):
    """
    Busca la ruta más rápida usando A* con heurística de distancia euclidiana.
    Args:
        G (networkx.MultiDiGraph): Grafo dirigido.
        origen (int): Nodo de origen.
        destino (int): Nodo de destino.
    Returns:
        list: Lista de nodos que forman la ruta óptima, o None si falla.
    """
    try:
        if G is None:
            raise ValueError("El grafo no está cargado.")
        ruta = nx.astar_path(G, origen, destino, heuristic=ox.distance.euclidean_dist_vec, weight='length')
        logging.info(f"Ruta A* encontrada: {ruta}")
        return ruta
    except Exception as e:
        logging.error(f"Error en A*: {e}")
        return None
    """
    Busca la ruta más rápida usando A* con heurística de distancia euclidiana.
    Args:
        G (networkx.MultiDiGraph): Grafo dirigido.
        origen (int): Nodo de origen.
        destino (int): Nodo de destino.
    Returns:
        list: Lista de nodos que forman la ruta óptima, o None si falla.
    """
    try:
        if G is None:
            raise ValueError("El grafo no está cargado.")
        ruta = nx.astar_path(G, origen, destino, heuristic=ox.distance.euclidean_dist_vec, weight='length')
        print(f"Ruta A* encontrada: {ruta}")
        return ruta
    except Exception as e:
        print(f"Error en A*: {e}")
        return None
