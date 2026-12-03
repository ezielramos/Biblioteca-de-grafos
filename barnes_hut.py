"""
Módulo que define la clase BarnesHut: el algoritmo de Fruchterman y
Reingold (1991) con la repulsión aproximada mediante la optimización
de Barnes y Hut (1986), que reduce su costo de O(n^2) a O(n log n).
"""

from fruchterman_reingold import FruchtermanReingold
from quadtree import QuadTree


class BarnesHut(FruchtermanReingold):
    """
    Fruchterman-Reingold con la optimización de Barnes-Hut.

    Usa exactamente las mismas fuerzas (atracción y gravedad), marco,
    temperatura y enfriamiento que FruchtermanReingold; solo cambia el cálculo de la
    repulsión:

    1. En cada iteración se construye un QuadTree con las posiciones de
       los nodos: el plano se divide en cuadrantes hasta que cada hoja
       tenga un nodo, y cada región guarda su masa (número de nodos) y
       su centro de masa. O(n log n)
    2. Para cada nodo se recorre el árbol: una región lejana
       (lado / distancia < theta) se trata como un solo punto con toda
       su masa, en lugar de sumar la fuerza de cada uno de sus nodos.
       O(log n) por nodo, O(n log n) en total.

    Con theta = 0 nunca se aproxima y el resultado es idéntico al de
    FruchtermanReingold. Barnes y Hut usan theta = 1.
    """

    nombre = "Barnes-Hut (1986) + Fruchterman-Reingold"
    prefijo_captura = "BH"

    def __init__(self, grafo, c: float = 0.2, iteraciones: int = 300,
                 semilla: int = None, gravedad: float = 0.25,
                 theta: float = 1.0):
        """
        Inicializa el algoritmo con posiciones aleatorias.

        :param grafo: objeto Grafo (no dirigido) a disponer
        :param c: constante C de la distancia ideal k = C * sqrt(A / n)
        :param iteraciones: número total de iteraciones
        :param semilla: semilla aleatoria para reproducir la disposición
        :param gravedad: intensidad de la atracción hacia el centro
        :param theta: umbral de Barnes-Hut; mayor = más rápido pero menos
                      preciso; 0 = cálculo exacto
        """
        self.theta = theta
        self.quadtree = QuadTree()
        super().__init__(grafo, c=c, iteraciones=iteraciones,
                         semilla=semilla, gravedad=gravedad)

    def _repulsion(self, fx, fy):
        """
        Suma a (fx, fy) la repulsión k^2 / d aproximada con el QuadTree
        de Barnes-Hut. Complejidad O(n log n).

        :param fx: lista de fuerzas en x (se modifica)
        :param fy: lista de fuerzas en y (se modifica)
        """
        arbol = self.quadtree
        arbol.construir(self.xs, self.ys)
        xs, ys, k2, theta = self.xs, self.ys, self.k2, self.theta
        for i in range(self.n):
            rx, ry = arbol.fuerza_repulsion(i, xs[i], ys[i], k2, theta)
            fx[i] += rx
            fy[i] += ry

    def info(self) -> str:
        """
        Texto con el estado del algoritmo que muestra el Visualizador.

        :return: cadena con la temperatura y theta
        """
        return "t={:.2f}  theta={}".format(self.temperatura, self.theta)
