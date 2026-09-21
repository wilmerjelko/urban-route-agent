"""Pruebas de la aplicación web con el cliente de pruebas de Flask."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web"))

import app_web  # noqa: E402

ORIGEN, DESTINO = "-12.0975,-77.0365", "-12.1010,-77.0300"


class TestAppWeb(unittest.TestCase):
    def setUp(self):
        self.cliente = app_web.app.test_client()

    def test_formulario_carga(self):
        self.assertEqual(self.cliente.get("/").status_code, 200)

    def test_ruta_por_coordenadas_con_cada_algoritmo(self):
        for algoritmo in app_web.ALGORITMOS:
            r = self.cliente.post("/", data={"origin": ORIGEN, "destination": DESTINO, "algorithm": algoritmo})
            html = r.data.decode("utf-8")
            self.assertEqual(r.status_code, 200)
            self.assertIn("Ruta óptima", html, algoritmo)
            self.assertIn("leaflet", html.lower(), "No se generó el mapa.")

    def test_entrada_invalida_no_rompe_la_app(self):
        r = self.cliente.post("/", data={"origin": "abc", "destination": "1", "algorithm": "dijkstra"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("Error", r.data.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
