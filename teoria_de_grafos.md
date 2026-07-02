# Teoría de Grafos _tropical_


### Definición formal

Un grafo es un par ordenado **_G_ = (_V_, _E_)**, donde:

- **_V_** es un conjunto finito y no vacío de elementos llamados vértices (o nodos).
- **_E_** es un conjunto de pares de vértices llamados aristas (o arcos).

Si los pares son ordenados entonces el grafo es dirigido (digrafo); si son no ordenados entonces es no dirigido.


### Tipos de Grafos

| Tipo | Descripción |
|---|---|
| **No dirigido** | Las aristas no tienen dirección: _{u, v} = {v, u}_ |
| **Dirigido (digrafo)** | Las aristas tienen dirección: _(u, v) ≠ (v, u)_ |
| **Ponderado** | Cada arista tiene un peso _w_: _E → ℝ_ |
| **Sin peso** | Todas las aristas tienen peso unitario |
| **Conexo** | Existe un camino entre todo par de vértices |
| **Acíclico** | No contiene ciclos |
| **Árbol** | Grafo no dirigido, conexo y acíclico |


### Factos

- **Grado** de un vértice _v — deg(v)_: número de aristas incidentes en _v_.
  - En digrafos: grado de entrada _deg⁻(v_) y grado de salida _deg⁺(v)_.
- **Camino**: secuencia de vértices _v₀, v₁, …, vₖ_ tal que _(vᵢ, vᵢ₊₁) ∈ E_ para todo _i_.
- **Camino simple**: camino sin vértices repetidos.
- **Ciclo**: camino donde _v₀ = vₖ_.
- **Distancia** _d(u, v)_: longitud del camino más corto entre _u y v_.
- **Diámetro** de _G: max { d(u, v) | u, v ∈ V }_.


### ¿Cómo representar un grafo?

#### Matriz de adyacencia

Matriz _A_ de dimensión _|V| × |V|_, donde:

```
A[i][j] = w(i,j)   si (i,j) ∈ E
A[i][j] = ∞         en caso contrario
```

¡Es la representación más adecuada para grafos densos!

#### Lista de adyacencia

Cada vértice _v_ almacena una lista de sus vecinos (y pesos).

```
adj[v] = [(u₁, w₁), (u₂, w₂), …]
```

Es la representación más adecuada para grafos dispersos (esta aplicación usa este modelo).


### En esta aplicación

El grafo modelado representa una red de carreteras empírica del estado de Tabasco, México:

- **17 vértices** — ciudades principales (cabeceras municipales) del estado.
- **Aristas ponderadas** — distancias en kilómetros por carretera.
- **No dirigido** — las rutas son bidireccionales.
- **Conexo** — existe al menos un camino entre cualquier par de ciudades.
