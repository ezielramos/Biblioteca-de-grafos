# Proyecto 5 - Disposición de grafos (parte I): método Spring de Eades

Visualización con **pygame** de la disposición (layout) de un grafo calculada con
el algoritmo de resortes **SPRING** de P. Eades (1984), descrito en
*Kobourov, "Spring Embedders and Force Directed Graph Drawing Algorithms"* (2012).
Los grafos se generan con los 6 modelos de `Generador_Grafo` de la biblioteca de grafos
de los proyectos anteriores.

## Estructura

```
.
├── nodo.py                # Clase Nodo
├── arista.py              # Clase Arista
├── grafo.py               # Clase Grafo (lista de adyacencia)
├── generadores_grafos.py  # Clase Generador_Grafo (6 modelos de generación)
├── grid.py                # Clase Grid: rejilla espacial para la repulsión en O(n)
├── spring.py              # Clase Spring: algoritmo de Eades (fuerzas y una iteración por paso)
├── visualizador.py        # Clase Visualizador: ventana pygame, animación y capturas
├── main.py                # Script principal (menú / línea de comandos)
├── requirements.txt
└── Proyecto_5_archivos/
    └── capturas/          # Spring_<Modelo>_Nodos=<n>.png (12 capturas)
```

## Clases

| Clase | Módulo | Descripción |
|---|---|---|
| `Nodo` | `nodo.py` | Vértice con `id` entero y `name` opcional. |
| `Arista` | `arista.py` | Conexión entre los nodos `u` y `v`. |
| `Grafo` | `grafo.py` | Lista de adyacencia; `agregar_arista`, `orden`, `cant_aristas`, `obtener_aristas`. |
| `Generador_Grafo` | `generadores_grafos.py` | Malla, Erdős–Rényi, Gilbert, geográfico simple, Barabási–Albert y Dorogovtsev–Mendes. |
| `Grid` | `grid.py` | Reparte los nodos en celdas y devuelve los nodos cercanos a un punto. |
| `Spring` | `spring.py` | Posiciones de los nodos, cálculo de fuerzas y `paso()` (una iteración). |
| `Visualizador` | `visualizador.py` | Ventana pygame: dibuja una iteración por cuadro, atiende eventos y guarda capturas. |

## Ejecución

Requiere Python 3.6 y `pip install -r requirements.txt` (pygame 2.6.1).

```bash
python main.py                       # menú interactivo
python main.py malla 100             # modelo y número de nodos (100 o 500)
python main.py gilbert 500 --semilla 7 --iteraciones 1000
python main.py --todos               # genera las 12 capturas sin animar
```

Modelos: `malla`, `erdosrenyi`, `gilbert`, `geografico`, `barabasialbert`,
`dorogovtsevmendes`.

Controles: **ESPACIO** pausa/reanuda · **S** guarda captura · **R** reinicia con
nuevas posiciones aleatorias · **ESC** o cerrar ventana para salir.

## Algoritmo

Los nodos se modelan como anillos de acero y las aristas como resortes. Se parte
de posiciones aleatorias y en cada una de las `M` iteraciones:

| Fuerza | Entre | Fórmula |
|---|---|---|
| Atracción (resorte logarítmico) | nodos adyacentes | `c1 · log(d / c2)` (nula cuando `d = c2`) |
| Repulsión (cuadrado inverso) | nodos **no** adyacentes | `c3 / d²` |
| Movimiento | cada nodo | `c4 · (fuerza total)` |

Constantes del artículo original: `c1 = 2`, `c2 = 1`, `c3 = 1`, `c4 = 0.1`.
Eades usa `M = 100` para grafos de unos 30 nodos; aquí se usan `M = 300` (100 nodos)
y `M = 800` (500 nodos) para que los grafos grandes se estabilicen.
Además, el desplazamiento de cada nodo por iteración se limita a `c2` para evitar
saltos bruscos al inicio.

> **Nota sobre la repulsión.** El resumen de Kobourov escribe la repulsión como
> `c3/√d`, pero en el mismo párrafo la describe como *"inverse square law force"*
> (ley del cuadrado inverso), que corresponde a `c3/d²`, como en el artículo original
> de Eades. Aquí se usa `c3/d²`.

### Complejidad O(m + n) por iteración

* **Atracción:** se recorre cada arista una vez → `O(m)`.
* **Repulsión:** en Eades cada nodo se repele con todos los no adyacentes, lo que
  costaría `O(n²)`. Siguiendo la variante en rejilla de Fruchterman y Reingold
  (Kobourov, p. 5), el plano se divide en celdas de lado `2·c2` y cada nodo solo se
  compara con los nodos de su celda y de las 8 vecinas; a más distancia la fuerza
  `c3/d²` es despreciable. Con nodos distribuidos de forma uniforme cada celda tiene
  un número constante de nodos → `O(n)`. Esta es la única aproximación respecto al
  algoritmo original y es la que permite el `O(m + n)`.

Medición (malla, 10 iteraciones): el tiempo crece de forma lineal con `n + m`.

| n | m | ms / iteración |
|---|---|---|
| 500 | 940 | 9 |
| 1000 | 1930 | 23 |
| 2000 | 3910 | 49 |
| 4000 | 7870 | 74 |
| 8000 | 15790 | 95 |

## Parámetros de los grafos

Se eligieron grafos poco densos (grado promedio ≈ 4) para que el dibujo sea legible.

| Modelo | 100 nodos | 500 nodos |
|---|---|---|
| Malla | `m=10, n=10` | `m=25, n=20` |
| Erdős–Rényi | `m=200` | `m=1000` |
| Gilbert | `p=0.05` | `p=0.01` |
| Geográfico simple | `r=0.18` | `r=0.07` |
| Barabási–Albert | `d=2` | `d=2` |
| Dorogovtsev–Mendes | — | — |

## Capturas y videos

| Modelo | 100 nodos | 500 nodos |
|---|---|---|
| Malla | [captura](Proyecto_5_archivos/capturas/Spring_Malla_Nodos=100.png) · [video](https://drive.google.com/file/d/1cnLYnOHX4rHzQCiP8_y5470IyyiDvjy3/view?usp=drive_link) | [captura](Proyecto_5_archivos/capturas/Spring_Malla_Nodos=500.png) · [video](https://drive.google.com/file/d/11cBcS-yQp65A71vJ2j9Fq_eV8Dy6oVLf/view?usp=drive_link) |
| Erdős–Rényi | [captura](Proyecto_5_archivos/capturas/Spring_Erdos-Renyi_Nodos=100.png) · [video](https://drive.google.com/file/d/1Gw41WhryHdzJaOFyCDOLMoDIX3PUQ-KP/view?usp=drive_link) | [captura](Proyecto_5_archivos/capturas/Spring_Erdos-Renyi_Nodos=500.png) · [video](https://drive.google.com/file/d/1EWCKx9r7_0-qaNVg7CebYmtNEYwwvaZ0/view?usp=drive_link) |
| Gilbert | [captura](Proyecto_5_archivos/capturas/Spring_Gilbert_Nodos=100.png) · [video](https://drive.google.com/file/d/13DcRhoV6fuxU34afIGNNKKmJAjWWS2Jq/view?usp=drive_link) | [captura](Proyecto_5_archivos/capturas/Spring_Gilbert_Nodos=500.png) · [video](https://drive.google.com/file/d/1yCw3EFMar6G-7hSQUhKHi_Enlf_6e7LG/view?usp=drive_link) |
| Geográfico simple | [captura](Proyecto_5_archivos/capturas/Spring_Geografico_simple_Nodos=100.png) · [video](https://drive.google.com/file/d/1eoYnPcXfEtXKGhCqFk6sgRXqt530IQkV/view?usp=drive_link) | [captura](Proyecto_5_archivos/capturas/Spring_Geografico_simple_Nodos=500.png) · [video](https://drive.google.com/file/d/19qMzVD5ztZErhKZvyEPxeE3Lc-b_7Xo3/view?usp=drive_link) |
| Barabási–Albert | [captura](Proyecto_5_archivos/capturas/Spring_Barabasi-Albert_Nodos=100.png) · [video](https://drive.google.com/file/d/1riQSysuYBREXhillW8wjmZHnSpX895l6/view?usp=drive_link) | [captura](Proyecto_5_archivos/capturas/Spring_Barabasi-Albert_Nodos=500.png) · [video](https://drive.google.com/file/d/1Q6oP1GSSCx89sCPedn6NyyaEb-jNAiqm/view?usp=drive_link) |
| Dorogovtsev–Mendes | [captura](Proyecto_5_archivos/capturas/Spring_Dorogovtsev-Mendes_Nodos=100.png) · [video](https://drive.google.com/file/d/1b5MqAv2OpbB4r_LR1usxZ0x-D4wGQVAi/view?usp=drive_link) | [captura](Proyecto_5_archivos/capturas/Spring_Dorogovtsev-Mendes_Nodos=500.png) · [video](https://drive.google.com/file/d/1RLf8c5Ehutjbw6Og_mmTSYQ0WvYQln6c/view?usp=drive_link) |

## Cambio en el generador Barabási–Albert

En la versión anterior de `grafoBarabasiAlbert`, `d` era a la vez el número de aristas
de cada nodo nuevo **y el grado máximo**: al llegar a grado `d` un nodo dejaba de
recibir aristas. Como cada nodo nuevo agrega `d` aristas, todos se saturaban y el grafo
resultaba casi regular (grado `d` en casi todos los nodos) y con forma de banda larga,
sin los "hubs" característicos del modelo. Se corrigió para seguir el modelo real:
cada nodo nuevo se conecta a `d` nodos distintos elegidos con probabilidad
proporcional a su grado, sin tope. Con `n = 500, d = 2` ahora aparecen hubs de grado
≈ 60.

## Observaciones

* Los grafos aleatorios (Gilbert, Erdős–Rényi) se dibujan como una nube compacta,
  algo esperado al no tener estructura geométrica; la malla y el modelo geográfico
  muestran claramente su estructura.
* Los nodos aislados no reciben fuerza de ningún resorte y permanecen cerca de su
  posición inicial.
* Como todo método de fuerzas que parte de posiciones aleatorias, puede quedar en un
  mínimo local: por ejemplo, la malla a veces termina "doblada" sobre sí misma
  (con aristas cruzadas). Con **R** se reinicia con otras posiciones aleatorias.
