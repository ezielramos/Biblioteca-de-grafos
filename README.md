# Proyecto 6 - Disposición de grafos (parte II): Fruchterman-Reingold y Barnes-Hut

Visualización con **pygame** de la disposición (layout) de un grafo calculada con
dos métodos dirigidos por fuerzas:

| Algoritmo | Clase | Complejidad por iteración |
|---|---|---|
| Fruchterman y Reingold (1991) | `FruchtermanReingold` | O(n² + m) |
| Fruchterman-Reingold con la optimización de Barnes y Hut (1986) | `BarnesHut` | O(n log n + m) |

Los grafos se generan con los 6 modelos de `Generador_Grafo` de los proyectos
anteriores. El algoritmo Spring de Eades (Proyecto 5) sigue disponible con
`--algoritmo spring`.

## Estructura (archivos nuevos del Proyecto 6)

```
.
├── fruchterman_reingold.py  # Clase FruchtermanReingold: fuerzas, temperatura, una iteración por paso
├── barnes_hut.py            # Clase BarnesHut(FruchtermanReingold): repulsión con el QuadTree
├── quadtree.py              # Clases QuadTree y NodoQuadtree de Barnes-Hut
├── test_layouts.py          # Pruebas (unittest)
├── visualizador.py          # Ahora anima cualquier layout y dibuja el QuadTree (tecla Q)
├── main.py                  # Opciones --algoritmo {spring, fr, bh} y --theta
└── Proyecto_6_archivos/
    └── capturas/            # FR_<Modelo>_Nodos=<n>.png y BH_<Modelo>_Nodos=<n>.png (24 capturas)
```

## Ejecución

Requiere Python 3.6 y `pip install -r requirements.txt` (pygame 2.6.1).

```bash
python main.py                                   # menú: algoritmo, modelo y nodos
python main.py malla 500 --algoritmo fr          # Fruchterman-Reingold O(n^2)
python main.py malla 500 --algoritmo bh          # Barnes-Hut O(n log n)
python main.py gilbert 500 --algoritmo bh --theta 0.5 --semilla 7
python main.py --todos --algoritmo fr --semilla 1   # 12 capturas FR sin animar
python main.py --todos --algoritmo bh --semilla 1   # 12 capturas BH sin animar
python -m unittest -v test_layouts               # pruebas
```

Controles: **ESPACIO** pausa/reanuda · **S** guarda captura · **R** reinicia con
nuevas posiciones aleatorias · **Q** muestra/oculta las regiones del QuadTree
(solo Barnes-Hut) · **ESC** o cerrar ventana para salir.

Las capturas de este repositorio se generaron con `--semilla 1`.

## Algoritmo de Fruchterman y Reingold (1991)

Los nodos se colocan en posiciones aleatorias dentro de un marco cuadrado de área
`A`. La distancia ideal entre nodos es `k = C · √(A / n)` y en cada iteración:

| Fuerza | Entre | Fórmula | Costo |
|---|---|---|---|
| Atracción | extremos de cada arista | `fa(d) = d² / k` | O(m) |
| Repulsión | **todos** los pares de nodos | `fr(d) = k² / d` | O(n²) |
| Gravedad | cada nodo y el centro del marco | `g · distancia` | O(n) |

Cada nodo se mueve en la dirección de su fuerza total, pero como máximo una
distancia igual a la **temperatura** `t`, y no puede salir del marco. La temperatura
empieza en `lado / 10` y se enfría de forma geométrica hasta `lado / 1000` en la
última iteración (300 iteraciones para 100 nodos, 500 para 500 nodos).

**Parámetros elegidos**

* `C = 0.2`. Fruchterman y Reingold fijan `C` de forma experimental. Con `C = 1`
  la repulsión empuja a los nodos contra las paredes del marco: en una malla de
  500 nodos ~250 quedaban pegados al borde; con `C = 0.2`, ninguno.
* `g = 0.25` (gravedad). No está en el artículo original; es la opción "Gravity"
  de la implementación de Fruchterman-Reingold de Gephi. Sin ella, los nodos
  aislados (sin aristas, frecuentes en Erdős–Rényi y Gilbert) solo reciben
  repulsión, terminan en las esquinas y el resto del grafo se ve diminuto. Con la
  gravedad, un nodo aislado queda a una distancia ≈ `k · √(n / g)` del centro,
  formando el anillo que se ve en las capturas.

## Optimización de Barnes y Hut (1986)

Calcular la repulsión entre todos los pares cuesta O(n²). Barnes y Hut agrupan
los nodos lejanos: la fuerza que un grupo lejano ejerce sobre un nodo se aproxima
por la de un solo punto, con la masa de todo el grupo, situado en su centro de
masa. En cada iteración (Zhonghua y Lingda, 2017, sec. C):

1. **Construir el QuadTree** (`QuadTree.construir`): el plano se divide en cuatro
   cuadrantes iguales mientras una región contenga más de un nodo, hasta que cada
   hoja tenga uno solo. O(n log n).
2. **Masa y centro de masa** (`QuadTree._combinar`): de abajo hacia arriba, cada
   región guarda cuántos nodos contiene y el promedio de sus posiciones.
3. **Fuerza** (`QuadTree.fuerza_repulsion`): para cada nodo se recorre el árbol
   en preorden. Si una región no contiene al nodo y `s / d < θ` (`s` = lado de la
   región, `d` = distancia a su centro de masa), toda la región aporta
   `masa · k² / d`; si no, se visitan sus hijos. O(log n) por nodo.

`BarnesHut` hereda de `FruchtermanReingold` y solo reemplaza la repulsión: la
atracción, la gravedad, el marco y la temperatura son los mismos, así que la
diferencia entre los dos algoritmos es únicamente la aproximación. Con `θ = 0`
nunca se aproxima y las fuerzas son idénticas a las de Fruchterman-Reingold (lo
comprueba `test_layouts.py`). Se usa `θ = 1`, como Barnes y Hut.

**Relación con los problemas de LeetCode 427 y 558.** `QuadTree` sigue la misma
estructura que la solución de esos problemas: `construir` divide en cuatro
cuadrantes y recurre como `construct`, `_hoja` crea una hoja como `_leaf`, y
`_combinar` une los cuatro hijos como `_merge`. La diferencia es que aquí se
dividen puntos en lugar de una matriz de 0 y 1, y `_combinar` acumula la masa en
lugar de fusionar hojas iguales.

### Mediciones

Tiempo de una iteración (malla, Python 3.6):

| n | m | Fruchterman-Reingold O(n²) | Barnes-Hut O(n log n) |
|---|---|---|---|
| 500 | 955 | 18 ms | 7 ms |
| 1000 | 1935 | 73 ms | 18 ms |
| 2000 | 3910 | 300 ms | 42 ms |
| 4000 | 7870 | 1205 ms | 80 ms |
| 8000 | 15820 | (≈ 4.8 s, no medido) | 183 ms |

Al duplicar `n`, Fruchterman-Reingold tarda ≈ 4 veces más (cuadrático) y
Barnes-Hut ≈ 2.2 veces más (n log n).

Error de la repulsión aproximada respecto a la exacta (Barabási–Albert, n = 1000):

| θ | Error mediano | Error percentil 95 | Tiempo de la repulsión |
|---|---|---|---|
| exacta | 0 % | 0 % | 95 ms |
| 0.5 | 0.18 % | 0.74 % | 55 ms |
| 1.0 | 0.88 % | 3.49 % | 30 ms |
| 1.5 | 2.49 % | 13.54 % | 32 ms |

## Capturas y videos

Todos los videos están en [esta carpeta de Google Drive](https://drive.google.com/drive/folders/1LJ7n78io-cjPPSF6NXO_Y3SMC1fHvXSc?usp=sharing).

| Modelo | FR · 100 nodos | FR · 500 nodos | BH · 100 nodos | BH · 500 nodos |
|---|---|---|---|---|
| Malla | [captura](Proyecto_6_archivos/capturas/FR_Malla_Nodos=100.png) · [video](https://drive.google.com/file/d/1VN-X12tpfkYixOuc2FPdoSFUsPuIiWJj/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/FR_Malla_Nodos=500.png) · [video](https://drive.google.com/file/d/1VpZB7mLkUzWeFbmdBZ-5MYDFCbxh44SA/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/BH_Malla_Nodos=100.png) · [video](https://drive.google.com/file/d/11e4-ODN8zWSlg8dJ8kMcTyaR5DPCG-Sg/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/BH_Malla_Nodos=500.png) · [video](https://drive.google.com/file/d/1Obb2ZE6PXqQtqpkpSkICwFlaRb5csw4k/view?usp=sharing) |
| Erdős–Rényi | [captura](Proyecto_6_archivos/capturas/FR_Erdos-Renyi_Nodos=100.png) · [video](https://drive.google.com/file/d/1-d7eolOz3ifEC5VmDQ9s702i7Vfx2tOp/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/FR_Erdos-Renyi_Nodos=500.png) · [video](https://drive.google.com/file/d/1CnU8WynnqLkYPgczro_mEOXhEuueM1bu/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/BH_Erdos-Renyi_Nodos=100.png) · [video](https://drive.google.com/file/d/1Cm__PmMhHG91EUZ7AKsL9OUJ1CdpZCkJ/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/BH_Erdos-Renyi_Nodos=500.png) · [video](https://drive.google.com/file/d/1OQpEWBMTwUvzFfwk1CO7Vwo-TRiaORCg/view?usp=sharing) |
| Gilbert | [captura](Proyecto_6_archivos/capturas/FR_Gilbert_Nodos=100.png) · [video](https://drive.google.com/file/d/13WFbPtZBnMHrNVQApUC73a5GmrKdjq1H/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/FR_Gilbert_Nodos=500.png) · [video](https://drive.google.com/file/d/120sraQYtJ828Sel6NClSB9fMAGWtRcg6/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/BH_Gilbert_Nodos=100.png) · [video](https://drive.google.com/file/d/1l3dfFecaNxsXbASl4Hg0k8gYDH4qqmX1/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/BH_Gilbert_Nodos=500.png) · [video](https://drive.google.com/file/d/1ftVhBt_p8jRbywrjZGnObz7_2rDmTD-S/view?usp=sharing) |
| Geográfico simple | [captura](Proyecto_6_archivos/capturas/FR_Geografico_simple_Nodos=100.png) · [video](https://drive.google.com/file/d/1Kgvd_4jsAzRfgf19FcQuuOvGIJA4gunP/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/FR_Geografico_simple_Nodos=500.png) · [video](https://drive.google.com/file/d/1NId7L464pMoF7nFQYU3kCm533aXfnfZN/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/BH_Geografico_simple_Nodos=100.png) · [video](https://drive.google.com/file/d/1YU6TPGJAeuPfjoMbk7lTla3JPiWUsUlv/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/BH_Geografico_simple_Nodos=500.png) · [video](https://drive.google.com/file/d/1cvgRS-buN1HB4e52zvAjeOSqWjg20Vfk/view?usp=sharing) |
| Barabási–Albert | [captura](Proyecto_6_archivos/capturas/FR_Barabasi-Albert_Nodos=100.png) · [video](https://drive.google.com/file/d/1YZf9t3MzwXz1xN1L8nsW-mlvU3UyZUEK/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/FR_Barabasi-Albert_Nodos=500.png) · [video](https://drive.google.com/file/d/12xKXxEIiqig1CuPXD0lhCa06R6ooEsUy/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/BH_Barabasi-Albert_Nodos=100.png) · [video](https://drive.google.com/file/d/1xuMYB0eQNMLYkeCGfpk53RxucAqN950d/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/BH_Barabasi-Albert_Nodos=500.png) · [video](https://drive.google.com/file/d/1nmkpe-SbpqyOdxmxDdM0LI7A106HIyF8/view?usp=sharing) |
| Dorogovtsev–Mendes | [captura](Proyecto_6_archivos/capturas/FR_Dorogovtsev-Mendes_Nodos=100.png) · [video](https://drive.google.com/file/d/1YF2GP3cgAJWrLoy3ijdJp8CZt3zQXgSX/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/FR_Dorogovtsev-Mendes_Nodos=500.png) · [video](https://drive.google.com/file/d/1hm0fvRYlHeTcCpn_PV2DoJ4oQsinom8Q/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/BH_Dorogovtsev-Mendes_Nodos=100.png) · [video](https://drive.google.com/file/d/1EIDCgqrMrd0av91-P5S6JLzaNKOwSvNa/view?usp=sharing) | [captura](Proyecto_6_archivos/capturas/BH_Dorogovtsev-Mendes_Nodos=500.png) · [video](https://drive.google.com/file/d/1a8Co6-ZvRbhZpb5jGoMb6xG0e0qTNkm7/view?usp=sharing) |

## Observaciones

* Con la misma semilla, Fruchterman-Reingold y Barnes-Hut llegan a dibujos casi
  idénticos con 100 nodos; con 500 nodos el pequeño error de la aproximación se
  acumula y los dibujos difieren, aunque muestran la misma estructura.
* La malla se dibuja como una rejilla regular y el modelo geográfico conserva su
  forma espacial; Barabási–Albert y Dorogovtsev–Mendes muestran sus "hubs".
* Erdős–Rényi y Gilbert forman una nube compacta con sus nodos aislados en un
  anillo alrededor (efecto de la gravedad).

## Referencias

* T. Fruchterman y E. Reingold, "Graph drawing by force-directed placement",
  *Software: Practice and Experience*, 21(11), 1991.
* J. Barnes y P. Hut, "A hierarchical O(N log N) force-calculation algorithm",
  *Nature*, 324, 1986.
* Y. Zhonghua y W. Lingda, "Accelerated Layout for Large-scale Network Based on
  Quadtree", IEEE, 2017.
* I. Berg, "The Barnes-Hut Galaxy Simulator",
  https://beltoforion.de/en/barnes-hut-galaxy-simulator/

---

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
