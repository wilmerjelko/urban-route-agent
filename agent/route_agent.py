# agent/route_agent.py

import json

def load_routes(file_path):
    """Carga rutas desde un archivo JSON."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data.get("routes", [])
    except Exception as e:
        print(f"Error al cargar rutas: {e}")
        return []

def validate_route(route):
    """Valida que la ruta tenga los campos necesarios."""
    required_keys = {"origin", "destination", "distance"}
    return isinstance(route, dict) and required_keys.issubset(route.keys())

def suggest_optimal_path(routes):
    """Sugiere la ruta más corta entre las disponibles."""
    valid_routes = [r for r in routes if validate_route(r)]
    if not valid_routes:
        return None
    return min(valid_routes, key=lambda r: r["distance"])

def display_route(route):
    """Muestra la ruta sugerida en formato legible."""
    if route:
        return f"Ruta óptima: {route['origin']} → {route['destination']} ({route['distance']} km)"
    return "No se encontró una ruta válida."
