import unittest
import agent.osm_data as osm_data
import agent.search_agent as search_agent

class TestSearchAgent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.G = osm_data.cargar_grafo()
        # Usar dos nodos reales del grafo para pruebas
        cls.nodos = list(cls.G.nodes)
        cls.origen = cls.nodos[0]
        cls.destino = cls.nodos[-1]

    def test_dijkstra(self):
        ruta = search_agent.buscar_ruta_dijkstra(self.G, self.origen, self.destino)
        self.assertIsInstance(ruta, list)
        self.assertGreater(len(ruta), 1)

    def test_aestrella(self):
        ruta = search_agent.buscar_ruta_aestrella(self.G, self.origen, self.destino)
        self.assertIsInstance(ruta, list)
        self.assertGreater(len(ruta), 1)

if __name__ == "__main__":
    unittest.main()
