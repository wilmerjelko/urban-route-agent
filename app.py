from agent.route_agent import load_routes, suggest_optimal_path

def main():
    routes = load_routes("data/routes.json")
    optimal = suggest_optimal_path(routes)
    print("Ruta sugerida:", optimal)

if __name__ == "__main__":
    main()
