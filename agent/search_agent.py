import networkx as nx
import osmnx as ox

def buscar_ruta_dijkstra(G, origen, destino):
    """
    Busca la ruta más corta usando Dijkstra.
    """
    return nx.shortest_path(G, origen, destino, weight='length')

def buscar_ruta_aestrella(G, origen, destino):
    """
    Busca la ruta más rápida usando A* con heurística de distancia euclidiana.
    """
    return nx.astar_path(G, origen, destino, heuristic=ox.distance.euclidean_dist_vec, weight='length')
