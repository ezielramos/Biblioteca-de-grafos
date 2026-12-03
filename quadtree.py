"""
Módulo que define el QuadTree de Barnes y Hut (1986), usado por el
algoritmo BarnesHut para aproximar las fuerzas de repulsión en
O(n log n) en lugar de O(n^2).

El árbol se construye con la misma estructura que la solución de los
problemas de LeetCode 427 (Construct Quad Tree) y 558 (Logical OR of
Two Quad-Trees):

    LeetCode            Barnes-Hut
    ---------------     --------------------------------------------
    _leaf(val)          _hoja(...)      hoja con un nodo del grafo
    _merge(4 hijos)     _combinar(...)  suma masas y centro de masa
    construct(grid)     construir(...)  divide en 4 cuadrantes y recurre

La diferencia es que aquí se divide una lista de puntos (posiciones de
los nodos del grafo) en lugar de una matriz de 0 y 1, y que dos nodos
del grafo nunca se fusionan: _combinar solo acumula la masa y el
centro de masa de los cuatro hijos (Zhonghua y Lingda, 2017, sec. C).
"""

# Profundidad máxima del árbol. Solo se alcanza si varios nodos del
# grafo ocupan prácticamente el mismo punto; en ese caso comparten hoja.
PROFUNDIDAD_MAXIMA = 32


class NodoQuadtree:
    """
    Nodo del QuadTree. Representa la región cuadrada
    [x0, x0 + lado] x [y0, y0 + lado] del plano.

    Atributos:
        x0, y0, lado: esquina inferior izquierda y lado del cuadrado
        masa:         número de nodos del grafo dentro de la región
        cx, cy:       centro de masa de esos nodos
        hijos:        None si es hoja; si no, lista [NO, NE, SO, SE]
                      (un hijo es None si su cuadrante está vacío)
        indices:      ids de los nodos del grafo guardados en la hoja
                      (vacía en los nodos internos)
    """

    __slots__ = ("x0", "y0", "lado", "masa", "cx", "cy", "hijos", "indices")

    def __init__(self, x0: float, y0: float, lado: float):
        """
        Inicializa un nodo vacío para la región indicada.

        :param x0: coordenada x de la esquina inferior izquierda
        :param y0: coordenada y de la esquina inferior izquierda
        :param lado: longitud del lado del cuadrado
        """
        self.x0, self.y0, self.lado = x0, y0, lado
        self.masa = 0
        self.cx = self.cy = 0.0
        self.hijos = None
        self.indices = []

    def es_hoja(self) -> bool:
        """
        :return: True si el nodo no tiene hijos
        """
        return self.hijos is None

    def contiene(self, x: float, y: float) -> bool:
        """
        Indica si el punto (x, y) está dentro de la región (incluyendo
        los bordes). Se usa una pequeña tolerancia porque el borde de
        un hijo (x0 + mitad + mitad) puede quedar, por redondeo, un poco
        antes que el borde de su padre.

        :return: True si el punto pertenece al cuadrado del nodo
        """
        eps = 1e-9 * self.lado
        return (self.x0 - eps <= x <= self.x0 + self.lado + eps and
                self.y0 - eps <= y <= self.y0 + self.lado + eps)


class QuadTree:
    """
    QuadTree de Barnes-Hut sobre las posiciones de los nodos del grafo.

    Uso en cada iteración del layout:
        1. construir(xs, ys): divide el plano en cuadrantes hasta que
           cada hoja contenga un solo nodo y calcula, de abajo hacia
           arriba, la masa y el centro de masa de cada región. O(n log n)
        2. fuerza_repulsion(i, ...): recorre el árbol de arriba hacia
           abajo; una región lejana (lado / distancia < theta) se trata
           como un único punto con toda su masa. O(log n) por nodo.
    """

    def __init__(self):
        """
        Inicializa un árbol vacío.
        """
        self.raiz = None
        self.xs = []
        self.ys = []

    # --------------------------------------------- bloques de construcción

    def _hoja(self, indices, x0: float, y0: float, lado: float) -> NodoQuadtree:
        """
        Crea una hoja con los nodos del grafo indicados (equivale a
        _leaf de LeetCode 427). Normalmente contiene un solo nodo; solo
        contiene más si se alcanzó PROFUNDIDAD_MAXIMA.

        :param indices: lista de ids de nodos del grafo
        :return: NodoQuadtree hoja con su masa y centro de masa
        """
        hoja = NodoQuadtree(x0, y0, lado)
        hoja.indices = indices
        hoja.masa = len(indices)
        hoja.cx = sum(self.xs[i] for i in indices) / hoja.masa
        hoja.cy = sum(self.ys[i] for i in indices) / hoja.masa
        return hoja

    def _combinar(self, x0: float, y0: float, lado: float,
                  no, ne, so, se) -> NodoQuadtree:
        """
        Crea un nodo interno a partir de sus cuatro hijos (equivale a
        _merge de LeetCode 427 / 558). En lugar de fusionar hojas
        iguales, acumula la masa de los hijos y calcula el centro de
        masa como el promedio de sus centros ponderado por su masa.

        :param no, ne, so, se: hijos noroeste, noreste, suroeste y
                               sureste (None si el cuadrante está vacío)
        :return: NodoQuadtree interno
        """
        nodo = NodoQuadtree(x0, y0, lado)
        nodo.hijos = [no, ne, so, se]
        for hijo in nodo.hijos:
            if hijo is not None:
                nodo.masa += hijo.masa
                nodo.cx += hijo.masa * hijo.cx
                nodo.cy += hijo.masa * hijo.cy
        nodo.cx /= nodo.masa
        nodo.cy /= nodo.masa
        return nodo

    # ----------------------------------------------------------- construcción

    def construir(self, xs, ys):
        """
        Construye el árbol para las posiciones dadas (equivale a
        construct de LeetCode 427): la región se divide en cuatro
        cuadrantes iguales mientras contenga más de un nodo del grafo,
        y los cuatro hijos se combinan con _combinar.

        :param xs: lista con la coordenada x de cada nodo (índice = id)
        :param ys: lista con la coordenada y de cada nodo (índice = id)
        """
        self.xs, self.ys = xs, ys
        if not xs:
            self.raiz = None
            return
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        lado = max(max_x - min_x, max_y - min_y, 1e-9)
        self.raiz = self._construir(list(range(len(xs))), min_x, min_y,
                                    lado, 0)

    def _construir(self, indices, x0: float, y0: float, lado: float,
                   profundidad: int):
        """
        Construye recursivamente el subárbol de la región indicada.

        :param indices: ids de los nodos del grafo dentro de la región
        :param profundidad: profundidad actual en el árbol
        :return: NodoQuadtree, o None si la región está vacía
        """
        if not indices:
            return None
        if len(indices) == 1 or profundidad >= PROFUNDIDAD_MAXIMA:
            return self._hoja(indices, x0, y0, lado)

        mitad = lado / 2
        mx, my = x0 + mitad, y0 + mitad
        no, ne, so, se = [], [], [], []
        xs, ys = self.xs, self.ys
        for i in indices:
            if ys[i] >= my:
                (ne if xs[i] >= mx else no).append(i)
            else:
                (se if xs[i] >= mx else so).append(i)

        p = profundidad + 1
        return self._combinar(
            x0, y0, lado,
            self._construir(no, x0, my, mitad, p),
            self._construir(ne, mx, my, mitad, p),
            self._construir(so, x0, y0, mitad, p),
            self._construir(se, mx, y0, mitad, p),
        )

    # -------------------------------------------------------------- fuerzas

    def fuerza_repulsion(self, i: int, x: float, y: float, k2: float,
                         theta: float):
        """
        Calcula la fuerza de repulsión de Fruchterman-Reingold
        (k^2 / d) que todos los demás nodos ejercen sobre el nodo i,
        usando la aproximación de Barnes-Hut.

        Se recorre el árbol en preorden desde la raíz. Si una región no
        contiene al nodo i y está lo bastante lejos (lado / d < theta),
        todos sus nodos se aproximan por un único punto de masa `masa`
        en su centro de masa; si no, se visitan sus hijos. Con
        theta = 0 nunca se aproxima y el resultado es exacto.

        :param i: id del nodo sobre el que actúa la fuerza
        :param x: coordenada x del nodo i
        :param y: coordenada y del nodo i
        :param k2: constante k^2 de Fruchterman-Reingold
        :param theta: umbral de Barnes-Hut (por ejemplo 1.0)
        :return: tupla (fx, fy) con la fuerza total sobre el nodo i
        """
        fx = fy = 0.0
        if self.raiz is None:
            return fx, fy
        xs, ys = self.xs, self.ys
        theta2 = theta * theta
        pila = [self.raiz]
        while pila:
            nodo = pila.pop()
            if nodo.hijos is None:
                # Hoja: fuerza exacta de cada nodo que contiene
                for j in nodo.indices:
                    if j == i:
                        continue
                    dx, dy = x - xs[j], y - ys[j]
                    d2 = dx * dx + dy * dy
                    if d2 > 0.0:
                        f = k2 / d2
                        fx += dx * f
                        fy += dy * f
                continue

            dx, dy = x - nodo.cx, y - nodo.cy
            d2 = dx * dx + dy * dy
            # Criterio de Barnes-Hut: lado / d < theta  <=>  lado^2 < theta^2 d^2
            if (d2 > 0.0 and nodo.lado * nodo.lado < theta2 * d2
                    and not nodo.contiene(x, y)):
                f = nodo.masa * k2 / d2
                fx += dx * f
                fy += dy * f
            else:
                for hijo in nodo.hijos:
                    if hijo is not None:
                        pila.append(hijo)
        return fx, fy

    # ---------------------------------------------------------- consultas

    def regiones(self):
        """
        Genera las regiones (x0, y0, lado) de todos los nodos del árbol.
        La usa el Visualizador para dibujar la división del plano.

        :return: generador de tuplas (x0, y0, lado)
        """
        pila = [self.raiz] if self.raiz is not None else []
        while pila:
            nodo = pila.pop()
            yield nodo.x0, nodo.y0, nodo.lado
            if nodo.hijos is not None:
                pila.extend(h for h in nodo.hijos if h is not None)

    def profundidad(self) -> int:
        """
        :return: profundidad máxima del árbol (la raíz tiene profundidad 0)
        """
        maxima = 0
        pila = [(self.raiz, 0)] if self.raiz is not None else []
        while pila:
            nodo, p = pila.pop()
            maxima = max(maxima, p)
            if nodo.hijos is not None:
                pila.extend((h, p + 1) for h in nodo.hijos if h is not None)
        return maxima
