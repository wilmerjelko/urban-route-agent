import osmnx as ox
import networkx as nx

def descargar_red_vial(distrito="San Isidro, Lima, Peru"):
    """
    Descarga la red vial del distrito usando OSMnx y la guarda en formato GraphML.
    """
    G = ox.graph_from_place(distrito, network_type='drive')
    ox.save_graphml(G, filepath="data/san_isidro.graphml")
    return G

def cargar_grafo(filepath="data/san_isidro.graphml"):
    """
    Carga el grafo desde un archivo GraphML.
    """
    return ox.load_graphml(filepath)
