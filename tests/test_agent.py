# tests/test_agent.py

from agent.route_agent import validate_route, suggest_optimal_path

def test_validate_route():
    valid = {"origin": "A", "destination": "B", "distance": 10}
    invalid = {"origin": "A", "destination": "B"}
    assert validate_route(valid) is True
    assert validate_route(invalid) is False

def test_suggest_optimal_path():
    routes = [
        {"origin": "A", "destination": "B", "distance": 10},
        {"origin": "C", "destination": "D", "distance": 5}
    ]
    optimal = suggest_optimal_path(routes)
    assert optimal["origin"] == "C"
    assert optimal["distance"] == 5
