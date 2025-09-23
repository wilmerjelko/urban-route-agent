
# Este archivo lo hice para probar que los algoritmos de búsqueda funcionan bien con el grafo real.
# Si algo falla aquí, revisa los nodos de prueba o el grafo cargado.

import unittest
import agent.osm_data as osm_data
import agent.search_agent as search_agent

class TestSearchAgent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.G = osm_data.cargar_grafo()
        if cls.G is None:
            raise RuntimeError("No se pudo cargar el grafo para las pruebas.")
        # Usar dos nodos reales del grafo para pruebas
        cls.nodos = list(cls.G.nodes)
        if len(cls.nodos) < 2:
            raise RuntimeError("El grafo tiene menos de dos nodos.")
        cls.origen = cls.nodos[0]
        cls.destino = cls.nodos[-1]

    def test_dijkstra(self):
        ruta = search_agent.buscar_ruta_dijkstra(self.G, self.origen, self.destino)
        self.assertIsInstance(ruta, list, "La ruta Dijkstra no es una lista.")
        self.assertGreater(len(ruta), 1, "La ruta Dijkstra es demasiado corta.")

    def test_aestrella(self):
        ruta = search_agent.buscar_ruta_aestrella(self.G, self.origen, self.destino)
        self.assertIsInstance(ruta, list, "La ruta A* no es una lista.")
        self.assertGreater(len(ruta), 1, "La ruta A* es demasiado corta.")

if __name__ == "__main__":
    unittest.main()
