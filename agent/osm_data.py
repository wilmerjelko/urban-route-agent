
# Este módulo lo hice para descargar y cargar el grafo vial de San Isidro usando OSMnx.
# Aquí puedes cambiar el distrito si quieres experimentar con otra ciudad.
import osmnx as ox
import networkx as nx


def descargar_red_vial(distrito="San Isidro, Lima, Peru", filepath="data/san_isidro.graphml"):
    """
    Descarga la red vial del distrito usando OSMnx y la guarda en formato GraphML.
    Args:
        distrito (str): Nombre del distrito o ciudad.
        filepath (str): Ruta donde guardar el grafo.
    Returns:
        networkx.MultiDiGraph: Grafo dirigido de la red vial.
    """
    try:
        if not isinstance(distrito, str) or not distrito:
            raise ValueError("El nombre del distrito debe ser un string no vacío.")
        G = ox.graph_from_place(distrito, network_type='drive')
        ox.save_graphml(G, filepath=filepath)
        print(f"Grafo descargado y guardado en {filepath}. Nodos: {len(G.nodes)}, Aristas: {len(G.edges)}")
        return G
    except Exception as e:
        print(f"Error al descargar el grafo: {e}")
        return None


def cargar_grafo(filepath="data/san_isidro.graphml"):
    """
    Carga el grafo desde un archivo GraphML.
    Args:
        filepath (str): Ruta del archivo GraphML.
    Returns:
        networkx.MultiDiGraph: Grafo dirigido cargado, o None si falla.
    """
    try:
        G = ox.load_graphml(filepath)
        print(f"Grafo cargado desde {filepath}. Nodos: {len(G.nodes)}, Aristas: {len(G.edges)}")
        return G
    except Exception as e:
        print(f"Error al cargar el grafo: {e}")
        return None
