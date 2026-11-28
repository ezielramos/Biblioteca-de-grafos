"""
Módulo que define la clase Grid, una rejilla espacial (spatial hashing)
usada por el algoritmo Spring para calcular las fuerzas de repulsión en
tiempo O(n) en lugar de O(n^2).
"""

import math


class Grid:
    """
    Rejilla uniforme que reparte los nodos en celdas cuadradas.

    La idea (variante en rejilla de Fruchterman y Reingold, descrita en
    Kobourov 2012, p. 5) es que la repulsión entre dos nodos lejanos es
    despreciable, por lo que cada nodo solo se compara con los nodos de
    su propia celda y de las 8 celdas vecinas. Si los nodos están
    distribuidos de forma más o menos uniforme, cada celda contiene un
    número constante de nodos y el cálculo total de la repulsión es O(n).
    """

    def __init__(self, tam_celda: float):
        """
        Inicializa una rejilla vacía.

        :param tam_celda: lado de cada celda. Debe ser mayor o igual al
                          radio de repulsión para no perder vecinos
        """
        self.tam_celda = tam_celda
        self.celdas = {}

    def celda_de(self, x: float, y: float):
        """
        Devuelve la celda (columna, fila) que contiene al punto (x, y).

        :param x: coordenada x del punto
        :param y: coordenada y del punto
        :return: tupla de enteros (columna, fila)
        """
        return (int(math.floor(x / self.tam_celda)),
                int(math.floor(y / self.tam_celda)))

    def construir(self, xs, ys):
        """
        Reparte todos los nodos en sus celdas. Complejidad O(n).

        :param xs: lista con la coordenada x de cada nodo (índice = id)
        :param ys: lista con la coordenada y de cada nodo (índice = id)
        """
        self.celdas = {}
        for i in range(len(xs)):
            clave = self.celda_de(xs[i], ys[i])
            if clave in self.celdas:
                self.celdas[clave].append(i)
            else:
                self.celdas[clave] = [i]

    def cercanos(self, x: float, y: float):
        """
        Genera los ids de los nodos en la celda del punto (x, y) y en
        sus 8 celdas vecinas.

        :param x: coordenada x del punto
        :param y: coordenada y del punto
        :return: generador de ids de nodos cercanos
        """
        cx, cy = self.celda_de(x, y)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                celda = self.celdas.get((cx + dx, cy + dy))
                if celda:
                    for j in celda:
                        yield j
