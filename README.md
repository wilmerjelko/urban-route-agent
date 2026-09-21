# Urban Route Agent

[![CI](https://github.com/wilmerjelko/urban-route-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/wilmerjelko/urban-route-agent/actions/workflows/ci.yml)

Agente de búsqueda que calcula la ruta de menor longitud entre dos puntos de la red vial real del distrito de San Isidro (Lima, Perú), para lo cual implementa los algoritmos de Dijkstra y A\*, los valida frente a una librería de referencia y compara de forma experimental el esfuerzo de búsqueda de ambos.

## Origen del proyecto

El repositorio se desarrolló entre el 22 y el 24 de setiembre de 2025 con el propósito de investigar y experimentar con agentes que buscan rutas óptimas sobre mapas urbanos reales, y contó con el aporte de Christian Vizcardo, quien corrigió el módulo de búsqueda para que superara las pruebas ([PR #1](https://github.com/wilmerjelko/urban-route-agent/pull/1)). En setiembre de 2026 se revisó el proyecto completo, puesto que la heurística original de A\* no aportaba información a la búsqueda, tal como se documenta en la sección de resultados, y a partir de dicha revisión se reescribió el módulo de búsqueda, se amplió el conjunto de pruebas, se incorporó el experimento comparativo y se automatizó la verificación mediante integración continua.

## Planteamiento

La red vial se modela como un grafo dirigido en el que los nodos son intersecciones y las aristas son tramos de vía cuyo costo es su longitud en metros, de manera que hallar la ruta más corta equivale a resolver el problema del camino mínimo entre dos nodos. El algoritmo de Dijkstra (1959) resuelve dicho problema expandiendo los nodos en orden creciente de costo acumulado, sin considerar hacia dónde se encuentra el destino, mientras que A\* (Hart, Nilsson y Raphael, 1968) ordena la expansión según la suma del costo acumulado y una estimación heurística del costo restante, con lo cual concentra la búsqueda en dirección al destino. Hart et al. demostraron que A\* conserva la optimalidad siempre que la heurística sea admisible, es decir, que nunca sobreestime el costo real, condición que en este proyecto se verifica mediante pruebas automatizadas y no solo se asume.

La heurística empleada es la distancia de gran círculo entre el nodo evaluado y el destino, la cual resulta admisible porque ningún recorrido sobre la red puede ser más corto que el arco que une sus extremos sobre la superficie terrestre, y se calcula con el mismo radio medio que utiliza OSMnx (6 371 009 m) a fin de que sea coherente con la longitud de las aristas. En su revisión sobre planificación de rutas en redes de transporte, Bast et al. (2016) ubican a A\* dentro de las técnicas dirigidas al objetivo, denominadas así porque orientan la búsqueda hacia el destino y evitan examinar los vértices que no se encuentran en esa dirección, que es justamente el efecto que este proyecto mide.

## Datos

La red proviene de OpenStreetMap (Haklay y Weber, 2008) y se descargó con OSMnx 2.0.6 (Boeing, 2017; Boeing, 2025) el 23 de setiembre de 2025, con el tipo de red `drive` para el lugar «San Isidro, Lima, Peru». El grafo resultante, almacenado en [`data/san_isidro.graphml`](data/san_isidro.graphml), contiene 1 358 nodos y 2 662 aristas en el sistema de referencia EPSG:4326, y dado que no es fuertemente conexo, los experimentos y las pruebas toman los pares origen-destino de su mayor componente fuertemente conexa, que agrupa 1 297 nodos.

## Implementación

| Componente | Descripción |
|---|---|
| [`agent/search_agent.py`](agent/search_agent.py) | Implementación propia de Dijkstra y A\* sobre una misma rutina con cola de prioridad, de modo que la única diferencia entre ambos sea la heurística, la cual devuelve la ruta, su costo en metros y el número de nodos expandidos |
| [`agent/osm_data.py`](agent/osm_data.py) | Descarga de la red con OSMnx y carga del grafo desde GraphML |
| [`web/app_web.py`](web/app_web.py) | Aplicación Flask que recibe origen y destino, ya sea como coordenadas o como identificador de nodo, permite elegir el algoritmo y dibuja la ruta sobre un mapa interactivo de Folium |
| [`experimentos/comparar_algoritmos.py`](experimentos/comparar_algoritmos.py) | Experimento reproducible que compara ambos algoritmos y genera [`experimentos/resultados.csv`](experimentos/resultados.csv) |
| [`tests/`](tests) | Pruebas automatizadas de los algoritmos y de la aplicación web |

El módulo `agent/route_agent.py`, junto con `app.py` y `data/routes.json`, corresponde a una primera versión que selecciona la ruta más corta de una lista predefinida y se conserva únicamente como antecedente, puesto que no interviene en la búsqueda sobre el grafo.

## Validación

NetworkX (Hagberg, Schult y Swart, 2008) se utiliza como oráculo independiente, de manera que las pruebas no confían en la implementación propia para juzgarse a sí misma. Sobre 40 pares elegidos al azar con semilla fija se comprueba que el costo obtenido por Dijkstra y por A\* coincide con el de `networkx.shortest_path_length`, que cada ruta devuelta es un camino existente en el grafo cuya longitud suma el costo informado, que la heurística no supera el costo real en ningún par ni la longitud de ninguna de las 2 662 aristas, con una tolerancia de un milímetro por redondeo, lo cual es condición suficiente para su consistencia, y que la búsqueda responde de forma controlada cuando no existe ruta o cuando el nodo no pertenece al grafo. Las pruebas de la aplicación web verifican, con el cliente de pruebas de Flask, que el formulario carga, que ambos algoritmos generan el mapa y que una entrada inválida no interrumpe el servicio.

## Resultados

El experimento evalúa 500 pares origen-destino, elegidos al azar con semilla 2025, cuya ruta tiene una longitud media de 2 863 m y una mediana de 2 581 m.

| Algoritmo | Nodos expandidos (media) | Nodos expandidos (mediana) | Tiempo por consulta (mediana) |
|---|---:|---:|---:|
| Dijkstra | 678,5 | 684 | 2,74 ms |
| A\* con distancia de gran círculo | 253,6 | 162 | 1,13 ms |

En los 500 pares ambos algoritmos obtuvieron exactamente el mismo costo que NetworkX, por lo que no se registró ninguna discrepancia, y A\* expandió menos nodos que Dijkstra en la totalidad de los casos, con una reducción global del 62,6 % en el número de nodos expandidos. Los tiempos se midieron en el equipo de desarrollo con Python 3.13 sobre Windows 11, conservando el menor de cinco repeticiones por par, y deben leerse como referencia, ya que dependen del equipo, a diferencia del número de nodos expandidos, que es determinista y reproducible.

La versión original del proyecto calculaba la heurística como distancia euclidiana entre coordenadas expresadas en grados, mientras que el costo de las aristas está en metros, y como consecuencia de esa mezcla de unidades la estimación resultaba unas cien mil veces menor que el costo real, por lo cual seguía siendo admisible pero prácticamente nula. Al medirla sobre los mismos 500 pares, dicha heurística expandió 339 235 nodos frente a los 339 238 de Dijkstra, es decir, una reducción del 0,00 %, en tanto que la heurística corregida expandió 126 797.

## Limitaciones

El costo considerado es la longitud del tramo, de modo que la ruta obtenida es la más corta y no necesariamente la más rápida, puesto que no se incorporan velocidades, semáforos ni tráfico. La red se limita al polígono distrital, por lo que las rutas que en la práctica convendría realizar por vías de distritos vecinos no se encuentran representadas, y refleja el estado de OpenStreetMap a la fecha de descarga. La aplicación web utiliza el servidor de desarrollo de Flask, adecuado para demostración y no para un entorno de producción.

## Ejecución

Se requiere Python 3.11 o superior.

```bash
pip install -r requirements.txt
python -m pytest
python experimentos/comparar_algoritmos.py
python web/app_web.py
```

La aplicación queda disponible en `http://127.0.0.1:5000`, donde el origen y el destino se ingresan como `latitud,longitud`, por ejemplo `-12.0975,-77.0365` y `-12.1010,-77.0300`. De manera alternativa puede ejecutarse en un contenedor:

```bash
docker build -t urban-route-agent .
docker run -p 5000:5000 urban-route-agent
```

Para trabajar con otro distrito basta con modificar `DISTRITO` y `GRAFO_PATH` en [`config.py`](config.py) y ejecutar `descargar_red_vial()` de `agent/osm_data.py`.

## Referencias

- Bast, H., Delling, D., Goldberg, A., Müller-Hannemann, M., Pajor, T., Sanders, P., Wagner, D., & Werneck, R. F. (2016). Route planning in transportation networks. En L. Kliemann & P. Sanders (Eds.), *Algorithm Engineering* (Lecture Notes in Computer Science, Vol. 9220, pp. 19–80). Springer. https://doi.org/10.1007/978-3-319-49487-6_2
- Boeing, G. (2017). OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks. *Computers, Environment and Urban Systems, 65*, 126–139. https://doi.org/10.1016/j.compenvurbsys.2017.05.004
- Boeing, G. (2025). Modeling and analyzing urban networks and amenities with OSMnx. *Geographical Analysis, 57*(4), 567–577. https://doi.org/10.1111/gean.70009
- Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik, 1*(1), 269–271. https://doi.org/10.1007/BF01386390
- Hagberg, A. A., Schult, D. A., & Swart, P. J. (2008). Exploring network structure, dynamics, and function using NetworkX. En *Proceedings of the 7th Python in Science Conference* (pp. 11–15). https://doi.org/10.25080/TCWV9851
- Haklay, M., & Weber, P. (2008). OpenStreetMap: User-generated street maps. *IEEE Pervasive Computing, 7*(4), 12–18. https://doi.org/10.1109/MPRV.2008.80
- Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. *IEEE Transactions on Systems Science and Cybernetics, 4*(2), 100–107. https://doi.org/10.1109/TSSC.1968.300136

Los datos cartográficos pertenecen a © los colaboradores de OpenStreetMap y se distribuyen bajo la licencia ODbL.
