# Algoritmo de Dijkstra


## Contexto histórico

Propuesto por Edsger W. Dijkstra (El Daddy Yankee de la Programación) en 1959 y publicado en _Numerische Mathematik_, el algoritmo resuelve el problema del camino más corto desde una fuente única
(_Single-Source Shortest Path_, SSSP) en grafos con pesos no negativos.

Es muy utilizado en redes de computadoras, enrutamiento y aplicaciones de mapas (e.g. Google Maps).

## Definición del problema

**Entrada**:
- Grafo ponderado _G = (V, E, w)_, con _w: E → ℝ₊_ (pesos no negativos).
- Vértice fuente _s ∈ V_.

**Salida**:
- Para todo _v ∈ V_: la distancia mínima _d(s, v)_ y el camino que la alcanza.


## Pseudocódigo formal

```
DIJKSTRA(G, s):
  para todo v ∈ V:
      dist[v] ← ∞
      prev[v] ← NULO
  dist[s] ← 0

  Q ← cola de prioridad mínima con todos los vértices
                           (prioridad = dist[v])

  mientras Q no esté vacía:
      u ← EXTRAER-MÍNIMO(Q)

      para cada vecino v de u:
          alt ← dist[u] + w(u, v)
          si alt < dist[v]:
              dist[v] ← alt
              prev[v] ← u
              DECREMENTAR-CLAVE(Q, v, alt)

  retornar dist, prev
```


## Invariante del algoritmo

Al extraer un vértice _u_ de _Q_, se cumple que _dist[u]_ es la distancia mínima desde _s_ hasta _u_.

Esta aplicación usa **montículo binario** vía `heapq` de Python:

```python
import heapq

def dijkstra(adj, ciudades, origen, dest):
    dist = {c: float("inf") for c in ciudades}
    prev = {c: None for c in ciudades}
    dist[origen] = 0
    heap = [(0, origen)]

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in adj.get(u, []):
            alt = dist[u] + w
            if alt < dist[v]:
                dist[v] = alt
                prev[v] = u
                heapq.heappush(heap, (alt, v))

    # reconstruir camino
    ruta, nodo = [], dest
    while nodo:
        ruta.append(nodo)
        nodo = prev[nodo]
    return dist[dest], list(reversed(ruta))
```


## Condición de correctitud

> El algoritmo de Dijkstra **no es correcto** en grafos con aristas de peso negativo.

Para grafos con pesos negativos se utiliza el Algoritmo de Bellman-Ford.


## Relajación de aristas

La operación clave del algoritmo es la _relajación_:

```
RELAX(u, v, w):
  si dist[u] + w(u,v) < dist[v]:
      dist[v] ← dist[u] + w(u,v)
      prev[v] ← u
```

Dijkstra garantiza que cada arista se relaja a lo sumo una vez.


## Reconstrucción del camino

El arreglo `prev` funciona como un árbol de caminos más cortos con raíz en _s_.
Para obtener el camino de _s_ a _t_:

```
RECONSTRUIR(prev, t):
  camino ← []
  nodo ← t
  mientras nodo ≠ NULO:
      camino.prepend(nodo)
      nodo ← prev[nodo]
  retornar camino
```

### ¡Disfruta el Algoritmo de Dijkstra en el mapa de Tabasco!