"""
Experimento: Dijkstra frente a A* sobre la red vial de San Isidro.

Toma pares origen-destino al azar, con semilla fija, dentro de la mayor componente
fuertemente conexa de la red, ejecuta ambos algoritmos sobre cada par y registra el
costo de la ruta, los nodos expandidos y el tiempo de ejecución. El costo se contrasta
además con NetworkX para confirmar que las dos implementaciones son óptimas.

Uso, desde la raíz del repositorio:
    python experimentos/comparar_algoritmos.py
"""
import csv
import os
import random
import statistics
import sys
import time

import networkx as nx

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.osm_data import cargar_grafo  # noqa: E402
from agent.search_agent import ALGORITMOS  # noqa: E402

SEMILLA = 2025
PARES = 500
REPETICIONES = 5  # se conserva el menor tiempo de cada par para atenuar el ruido del sistema
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados.csv")


def medir(algoritmo, G, origen, destino):
    mejor = float("inf")
    for _ in range(REPETICIONES):
        inicio = time.perf_counter()
        resultado = algoritmo(G, origen, destino)
        mejor = min(mejor, time.perf_counter() - inicio)
    return resultado, mejor * 1000


def main():
    G = cargar_grafo()
    componente = sorted(max(nx.strongly_connected_components(G), key=len))
    azar = random.Random(SEMILLA)
    pares = [tuple(azar.sample(componente, 2)) for _ in range(PARES)]

    filas, discrepancias = [], 0
    for origen, destino in pares:
        referencia = nx.shortest_path_length(G, origen, destino, weight="length")
        fila = {"origen": origen, "destino": destino, "costo_m": round(referencia, 3)}
        for nombre, algoritmo in ALGORITMOS.items():
            resultado, ms = medir(algoritmo, G, origen, destino)
            if abs(resultado.costo_m - referencia) > 1e-6:
                discrepancias += 1
            fila[f"{nombre}_expandidos"] = resultado.nodos_expandidos
            fila[f"{nombre}_ms"] = round(ms, 4)
        filas.append(fila)

    with open(SALIDA, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)

    def resumen(columna):
        valores = [fila[columna] for fila in filas]
        return statistics.mean(valores), statistics.median(valores)

    print(f"Grafo: {G.number_of_nodes()} nodos, {G.number_of_edges()} aristas; "
          f"mayor componente fuertemente conexa: {len(componente)} nodos")
    print(f"Pares evaluados: {PARES} (semilla {SEMILLA}); discrepancias de costo frente a NetworkX: {discrepancias}")
    media_costo, mediana_costo = resumen("costo_m")
    print(f"Longitud de ruta: media {media_costo:.0f} m, mediana {mediana_costo:.0f} m")
    for nombre in ALGORITMOS:
        media_e, mediana_e = resumen(f"{nombre}_expandidos")
        media_t, mediana_t = resumen(f"{nombre}_ms")
        print(f"{nombre:>10}: expandidos media {media_e:.1f}, mediana {mediana_e:.0f} | "
              f"tiempo media {media_t:.3f} ms, mediana {mediana_t:.3f} ms")
    total_d = sum(f["dijkstra_expandidos"] for f in filas)
    total_a = sum(f["a_estrella_expandidos"] for f in filas)
    print(f"Reducción de nodos expandidos con A*: {100 * (1 - total_a / total_d):.1f} %")
    menos = sum(1 for f in filas if f["a_estrella_expandidos"] < f["dijkstra_expandidos"])
    print(f"Pares en los que A* expandió menos nodos: {menos} de {PARES}")


if __name__ == "__main__":
    main()
