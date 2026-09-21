"""
Pruebas de los algoritmos de búsqueda sobre el grafo real de San Isidro.

NetworkX actúa como oráculo independiente: la implementación propia de Dijkstra y de A*
debe obtener el mismo costo mínimo que ``networkx.shortest_path_length``.
"""
import math
import random
import unittest

import networkx as nx

import agent.osm_data as osm_data
import agent.search_agent as search_agent

SEMILLA = 2025
PARES = 40
TOLERANCIA_M = 1e-6


class TestSearchAgent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.G = osm_data.cargar_grafo()
        if cls.G is None:
            raise RuntimeError("No se pudo cargar el grafo para las pruebas.")
        # La red no es fuertemente conexa, por lo que los pares se toman de su mayor
        # componente fuertemente conexa, donde la existencia de ruta está garantizada.
        componente = sorted(max(nx.strongly_connected_components(cls.G), key=len))
        azar = random.Random(SEMILLA)
        cls.pares = [tuple(azar.sample(componente, 2)) for _ in range(PARES)]
        cls.origen, cls.destino = cls.pares[0]
        cls.fuera = sorted(set(cls.G.nodes) - set(componente))

    def _longitud(self, ruta):
        return sum(search_agent._costo_arista(self.G, u, v, "length") for u, v in zip(ruta, ruta[1:]))

    def test_dijkstra(self):
        ruta = search_agent.buscar_ruta_dijkstra(self.G, self.origen, self.destino)
        self.assertIsInstance(ruta, list, "La ruta Dijkstra no es una lista.")
        self.assertGreater(len(ruta), 1, "La ruta Dijkstra es demasiado corta.")

    def test_aestrella(self):
        ruta = search_agent.buscar_ruta_aestrella(self.G, self.origen, self.destino)
        self.assertIsInstance(ruta, list, "La ruta A* no es una lista.")
        self.assertGreater(len(ruta), 1, "La ruta A* es demasiado corta.")

    def test_costo_optimo_coincide_con_networkx(self):
        for origen, destino in self.pares:
            esperado = nx.shortest_path_length(self.G, origen, destino, weight="length")
            for nombre, algoritmo in search_agent.ALGORITMOS.items():
                resultado = algoritmo(self.G, origen, destino)
                self.assertTrue(resultado.encontrada, f"{nombre} no halló ruta {origen}->{destino}")
                self.assertAlmostEqual(resultado.costo_m, esperado, delta=TOLERANCIA_M,
                                       msg=f"{nombre} no es óptimo en {origen}->{destino}")

    def test_la_ruta_es_un_camino_valido_del_grafo(self):
        for origen, destino in self.pares:
            for algoritmo in search_agent.ALGORITMOS.values():
                resultado = algoritmo(self.G, origen, destino)
                self.assertEqual(resultado.ruta[0], origen)
                self.assertEqual(resultado.ruta[-1], destino)
                for u, v in zip(resultado.ruta, resultado.ruta[1:]):
                    self.assertTrue(self.G.has_edge(u, v), f"La arista {u}->{v} no existe.")
                self.assertAlmostEqual(self._longitud(resultado.ruta), resultado.costo_m, delta=TOLERANCIA_M)

    def test_heuristica_es_admisible(self):
        # h(n) nunca debe superar el costo real mínimo hasta el destino (Hart et al., 1968).
        for origen, destino in self.pares:
            real = nx.shortest_path_length(self.G, origen, destino, weight="length")
            h = search_agent.distancia_gran_circulo(self.G, origen, destino)
            self.assertLessEqual(h, real + TOLERANCIA_M)

    def test_heuristica_no_supera_la_longitud_de_ninguna_arista(self):
        # Condición suficiente para que la heurística sea consistente en toda la red.
        for u, v, datos in self.G.edges(data=True):
            h = search_agent.distancia_gran_circulo(self.G, u, v)
            self.assertLessEqual(h, float(datos["length"]) + 1e-3, f"Arista {u}->{v}")

    def test_aestrella_no_expande_mas_nodos_que_dijkstra(self):
        total_d = sum(search_agent.dijkstra(self.G, o, d).nodos_expandidos for o, d in self.pares)
        total_a = sum(search_agent.a_estrella(self.G, o, d).nodos_expandidos for o, d in self.pares)
        self.assertLess(total_a, total_d)

    def test_sin_ruta_devuelve_resultado_vacio(self):
        if not self.fuera:
            self.skipTest("El grafo es fuertemente conexo.")
        sin_ruta = None
        for nodo in self.fuera:
            if not nx.has_path(self.G, self.origen, nodo):
                sin_ruta = nodo
                break
        if sin_ruta is None:
            self.skipTest("Todos los nodos son alcanzables desde el origen de prueba.")
        resultado = search_agent.a_estrella(self.G, self.origen, sin_ruta)
        self.assertFalse(resultado.encontrada)
        self.assertTrue(math.isinf(resultado.costo_m))
        self.assertIsNone(search_agent.buscar_ruta_aestrella(self.G, self.origen, sin_ruta))

    def test_nodo_inexistente(self):
        with self.assertRaises(ValueError):
            search_agent.dijkstra(self.G, self.origen, -1)


if __name__ == "__main__":
    unittest.main()
