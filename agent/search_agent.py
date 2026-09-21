"""
Algoritmos de búsqueda de caminos mínimos sobre la red vial.

Se implementan Dijkstra (1959) y A* (Hart, Nilsson y Raphael, 1968) sobre una misma
rutina de búsqueda de costo uniforme, de modo que la única diferencia entre ambos sea
la heurística, lo cual permite comparar de manera directa la cantidad de nodos que
cada uno expande. El costo de una arista es su atributo ``length``, que OSMnx expresa
en metros.
"""
import heapq
import itertools
import logging
import math
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

RADIO_TIERRA_M = 6_371_009  # radio medio terrestre, el mismo que emplea OSMnx


@dataclass
class ResultadoBusqueda:
    """Resultado de una búsqueda: la ruta, su costo en metros y el esfuerzo realizado."""
    ruta: list = field(default_factory=list)
    costo_m: float = math.inf
    nodos_expandidos: int = 0

    @property
    def encontrada(self):
        return bool(self.ruta)


def distancia_gran_circulo(G, u, v):
    """
    Distancia de gran círculo, en metros, entre dos nodos del grafo (fórmula del haversine).

    Las coordenadas ``x`` e ``y`` de los nodos están en grados (EPSG:4326), por lo que no
    pueden restarse directamente cuando el costo de las aristas está en metros. Dado que
    ningún recorrido por la red puede ser más corto que el arco de gran círculo entre sus
    extremos, esta distancia nunca sobreestima el costo real y, por tanto, es una
    heurística admisible y consistente para A*.
    """
    lat1, lon1 = math.radians(G.nodes[u]["y"]), math.radians(G.nodes[u]["x"])
    lat2, lon2 = math.radians(G.nodes[v]["y"]), math.radians(G.nodes[v]["x"])
    a = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * RADIO_TIERRA_M * math.asin(math.sqrt(a))


def _costo_arista(G, u, v, peso):
    """Menor costo entre las aristas paralelas que unen ``u`` con ``v`` (el grafo es un MultiDiGraph)."""
    return min(float(datos.get(peso, math.inf)) for datos in G[u][v].values())


def _buscar(G, origen, destino, heuristica, peso="length"):
    if G is None:
        raise ValueError("El grafo no está cargado.")
    if origen not in G or destino not in G:
        raise ValueError("El origen o el destino no pertenecen al grafo.")

    contador = itertools.count()  # desempate estable dentro de la cola de prioridad
    frontera = [(heuristica(origen), next(contador), origen)]
    costo = {origen: 0.0}
    padre = {origen: None}
    cerrados = set()

    while frontera:
        _, _, actual = heapq.heappop(frontera)
        if actual in cerrados:
            continue
        cerrados.add(actual)
        if actual == destino:
            ruta = []
            while actual is not None:
                ruta.append(actual)
                actual = padre[actual]
            return ResultadoBusqueda(ruta[::-1], costo[destino], len(cerrados))
        for vecino in G.successors(actual):
            if vecino in cerrados:
                continue
            nuevo = costo[actual] + _costo_arista(G, actual, vecino, peso)
            if nuevo < costo.get(vecino, math.inf):
                costo[vecino] = nuevo
                padre[vecino] = actual
                heapq.heappush(frontera, (nuevo + heuristica(vecino), next(contador), vecino))

    return ResultadoBusqueda(nodos_expandidos=len(cerrados))


def dijkstra(G, origen, destino, peso="length"):
    """Camino mínimo con el algoritmo de Dijkstra, equivalente a A* con heurística nula."""
    return _buscar(G, origen, destino, lambda n: 0.0, peso)


def a_estrella(G, origen, destino, peso="length"):
    """Camino mínimo con A*, guiado por la distancia de gran círculo hacia el destino."""
    return _buscar(G, origen, destino, lambda n: distancia_gran_circulo(G, n, destino), peso)


ALGORITMOS = {"dijkstra": dijkstra, "a_estrella": a_estrella}


def _solo_ruta(funcion, nombre, G, origen, destino):
    try:
        resultado = funcion(G, origen, destino)
    except Exception as e:
        logger.error("Error en %s: %s", nombre, e)
        return None
    if not resultado.encontrada:
        logger.info("%s: no existe ruta entre %s y %s", nombre, origen, destino)
        return None
    logger.info("%s: %d nodos en la ruta, %.0f m, %d nodos expandidos",
                nombre, len(resultado.ruta), resultado.costo_m, resultado.nodos_expandidos)
    return resultado.ruta


def buscar_ruta_dijkstra(G, origen, destino):
    """Devuelve solo la lista de nodos de la ruta, o ``None`` si no existe."""
    return _solo_ruta(dijkstra, "Dijkstra", G, origen, destino)


def buscar_ruta_aestrella(G, origen, destino):
    """Devuelve solo la lista de nodos de la ruta, o ``None`` si no existe."""
    return _solo_ruta(a_estrella, "A*", G, origen, destino)
