"""
Módulo que define la clase Spring, implementación del algoritmo de
resortes de P. Eades (1984) para calcular la disposición (layout) de un
grafo en el plano.
"""

import math
import random
from grid import Grid


class Spring:
    """
    Calcula la disposición de un grafo con el método Spring de Eades.

    Los nodos se modelan como anillos de acero y las aristas como
    resortes. Partiendo de posiciones aleatorias, en cada iteración:

    * cada arista (u, v) ejerce una fuerza de atracción logarítmica
      ``c1 * log(d / c2)``, que es nula cuando la distancia d es igual a
      la longitud ideal c2 (si d < c2 la fuerza es negativa y separa);
    * cada par de nodos NO adyacentes se repele con una fuerza de
      cuadrado inverso ``c3 / d^2``;
    * cada nodo se mueve ``c4 * (fuerza total sobre el nodo)``.

    Para que cada iteración cueste O(m + n), la repulsión solo se calcula
    entre nodos cercanos usando una rejilla espacial (ver grid.py): las
    fuerzas de atracción cuestan O(m) y las de repulsión O(n).

    Las posiciones se guardan en listas indexadas por el id del nodo
    (no en los objetos Nodo), porque los generadores crean un objeto
    Nodo nuevo por cada arista.
    """

    nombre = "Spring (Eades 1984)"
    prefijo_captura = "Spring"

    def __init__(self, grafo, c1: float = 2.0, c2: float = 1.0,
                 c3: float = 1.0, c4: float = 0.1, iteraciones: int = 100,
                 radio_repulsion: float = 2.0, paso_maximo: float = 1.0,
                 semilla: int = None):
        """
        Inicializa el algoritmo con posiciones aleatorias.

        Los valores por defecto de c1, c2, c3, c4 e iteraciones (M) son
        los del artículo original de Eades.

        :param grafo: objeto Grafo (no dirigido) a disponer
        :param c1: intensidad de los resortes (atracción)
        :param c2: longitud ideal de una arista
        :param c3: intensidad de la repulsión
        :param c4: factor de movimiento por iteración
        :param iteraciones: número total de iteraciones M
        :param radio_repulsion: distancia (en múltiplos de c2) a partir
                                de la cual se ignora la repulsión
        :param paso_maximo: desplazamiento máximo de un nodo en una
                            iteración (en múltiplos de c2); evita que
                            los nodos "salten" cuando las fuerzas son
                            muy grandes al inicio
        :param semilla: semilla aleatoria para reproducir la disposición
        """
        self.grafo = grafo
        self.n = grafo.orden()
        self.c1, self.c2, self.c3, self.c4 = c1, c2, c3, c4
        self.iteraciones = iteraciones
        self.radio = radio_repulsion * c2
        self.paso_maximo = paso_maximo * c2
        self.rng = random.Random(semilla)

        self.aristas = [(e.u.id, e.v.id) for e in grafo.obtener_aristas()
                        if e.u.id != e.v.id]
        self.adyacentes = [set() for _ in range(self.n)]
        for u, v in self.aristas:
            self.adyacentes[u].add(v)
            self.adyacentes[v].add(u)

        self.grid = Grid(self.radio)
        self.reiniciar()

    def reiniciar(self):
        """
        Coloca los nodos en posiciones aleatorias (como indica el
        algoritmo SPRING de Eades) dentro de un cuadrado cuya área crece
        con n (densidad constante) y reinicia el contador de
        iteraciones. O(n).
        """
        lado = self.c2 * math.sqrt(self.n) * 1.5
        self.xs = [self.rng.uniform(0, lado) for _ in range(self.n)]
        self.ys = [self.rng.uniform(0, lado) for _ in range(self.n)]
        self.iteracion = 0
        self.desplazamiento = 0.0

    def terminado(self) -> bool:
        """
        Indica si ya se ejecutaron las M iteraciones.

        :return: True si iteracion >= iteraciones
        """
        return self.iteracion >= self.iteraciones

    def _distancia(self, i: int, j: int):
        """
        Calcula el vector y la distancia entre los nodos i y j. Si ambos
        coinciden en el mismo punto, se separan con un vector aleatorio
        pequeño para evitar divisiones entre cero.

        :return: tupla (dx, dy, d) con dx = x_j - x_i, dy = y_j - y_i
        """
        dx = self.xs[j] - self.xs[i]
        dy = self.ys[j] - self.ys[i]
        d = math.hypot(dx, dy)
        if d < 1e-9:
            angulo = self.rng.uniform(0, 2 * math.pi)
            dx, dy, d = math.cos(angulo) * 1e-3, math.sin(angulo) * 1e-3, 1e-3
        return dx, dy, d

    def fuerzas(self):
        """
        Calcula la fuerza total que actúa sobre cada nodo.

        Atracción: O(m), una vez por arista.
        Repulsión: O(n) con la rejilla, solo entre nodos no adyacentes
        cuya distancia es menor que el radio de repulsión.

        :return: tupla de listas (fx, fy) indexadas por id de nodo
        """
        fx = [0.0] * self.n
        fy = [0.0] * self.n

        # Atracción logarítmica de los resortes: c1 * log(d / c2)
        for u, v in self.aristas:
            dx, dy, d = self._distancia(u, v)
            f = self.c1 * math.log(d / self.c2)
            ux, uy = dx / d, dy / d
            fx[u] += f * ux
            fy[u] += f * uy
            fx[v] -= f * ux
            fy[v] -= f * uy

        # Repulsión de cuadrado inverso entre nodos no adyacentes: c3 / d^2
        self.grid.construir(self.xs, self.ys)
        for i in range(self.n):
            ady = self.adyacentes[i]
            for j in self.grid.cercanos(self.xs[i], self.ys[i]):
                if j <= i or j in ady:
                    continue
                dx, dy, d = self._distancia(i, j)
                if d > self.radio:
                    continue
                f = self.c3 / (d * d)
                ux, uy = dx / d, dy / d
                fx[i] -= f * ux
                fy[i] -= f * uy
                fx[j] += f * ux
                fy[j] += f * uy

        return fx, fy

    def paso(self) -> bool:
        """
        Ejecuta una iteración del algoritmo: calcula las fuerzas y mueve
        cada nodo c4 * fuerza (limitado a paso_maximo). Complejidad
        O(m + n).

        :return: True si se ejecutó la iteración, False si ya se habían
                 completado las M iteraciones
        """
        if self.terminado():
            return False
        fx, fy = self.fuerzas()
        total = 0.0
        for i in range(self.n):
            mx, my = self.c4 * fx[i], self.c4 * fy[i]
            largo = math.hypot(mx, my)
            if largo > self.paso_maximo:
                mx *= self.paso_maximo / largo
                my *= self.paso_maximo / largo
                largo = self.paso_maximo
            self.xs[i] += mx
            self.ys[i] += my
            total += largo
        self.desplazamiento = total / self.n if self.n else 0.0
        self.iteracion += 1
        return True

    def ejecutar(self):
        """
        Ejecuta todas las iteraciones restantes sin dibujar.
        Complejidad O(M (m + n)).
        """
        while self.paso():
            pass

    def posiciones(self):
        """
        Devuelve las posiciones actuales de los nodos.

        :return: lista de tuplas (x, y) indexada por id de nodo
        """
        return list(zip(self.xs, self.ys))
