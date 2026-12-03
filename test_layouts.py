"""
Pruebas de los algoritmos de disposición del Proyecto 6.

Ejecutar con:  python -m unittest -v test_layouts
"""

import math
import random
import unittest

from generadores_grafos import Generador_Grafo
from fruchterman_reingold import FruchtermanReingold
from barnes_hut import BarnesHut
from quadtree import QuadTree

GG = Generador_Grafo()


def grafo_prueba(n=300, semilla=1):
    random.seed(semilla)
    return GG.grafoBarabasiAlbert(n, 2)


class QuadTreeTests(unittest.TestCase):
    def setUp(self):
        rng = random.Random(3)
        self.xs = [rng.uniform(0, 100) for _ in range(500)]
        self.ys = [rng.uniform(0, 100) for _ in range(500)]
        self.arbol = QuadTree()
        self.arbol.construir(self.xs, self.ys)

    def test_masa_y_centro_de_masa(self):
        """Cada región guarda cuántos nodos tiene y su centro de masa."""
        pila = [self.arbol.raiz]
        while pila:
            nodo = pila.pop()
            dentro = [i for i in range(500)
                      if nodo.contiene(self.xs[i], self.ys[i])]
            self.assertEqual(nodo.masa, len(dentro))
            self.assertAlmostEqual(nodo.cx, sum(self.xs[i] for i in dentro) / len(dentro))
            self.assertAlmostEqual(nodo.cy, sum(self.ys[i] for i in dentro) / len(dentro))
            if nodo.hijos is None:
                self.assertEqual(len(nodo.indices), 1)  # una hoja = un nodo
            else:
                pila.extend(h for h in nodo.hijos if h is not None)

    def test_todos_los_nodos_en_una_hoja(self):
        vistos = []
        pila = [self.arbol.raiz]
        while pila:
            nodo = pila.pop()
            if nodo.hijos is None:
                vistos.extend(nodo.indices)
            else:
                pila.extend(h for h in nodo.hijos if h is not None)
        self.assertEqual(sorted(vistos), list(range(500)))

    def test_puntos_repetidos_no_recursan_sin_fin(self):
        arbol = QuadTree()
        arbol.construir([5.0] * 50 + [1.0], [5.0] * 50 + [1.0])
        self.assertEqual(arbol.raiz.masa, 51)
        self.assertLessEqual(arbol.profundidad(), 32)


class FuerzasTests(unittest.TestCase):
    def setUp(self):
        grafo = grafo_prueba()
        self.fr = FruchtermanReingold(grafo, semilla=5)
        self.bh0 = BarnesHut(grafo, semilla=5, theta=0.0)
        self.bh1 = BarnesHut(grafo, semilla=5, theta=1.0)

    def test_misma_posicion_inicial(self):
        self.assertEqual(self.fr.xs, self.bh0.xs)
        self.assertEqual(self.fr.ys, self.bh1.ys)

    def test_theta_cero_es_exacto(self):
        """Con theta = 0 Barnes-Hut da las mismas fuerzas que FR O(n^2)."""
        fx, fy = self.fr.fuerzas()
        bx, by = self.bh0.fuerzas()
        for i in range(self.fr.n):
            self.assertAlmostEqual(fx[i], bx[i], places=6)
            self.assertAlmostEqual(fy[i], by[i], places=6)

    def test_theta_uno_error_pequeno(self):
        """Con theta = 1 la repulsión aproximada difiere poco de la exacta."""
        n = self.fr.n
        ex, ey = [0.0] * n, [0.0] * n
        ax, ay = [0.0] * n, [0.0] * n
        self.fr._repulsion(ex, ey)
        self.bh1._repulsion(ax, ay)
        errores = sorted(math.hypot(ex[i] - ax[i], ey[i] - ay[i]) /
                         math.hypot(ex[i], ey[i]) for i in range(n))
        self.assertLess(errores[n // 2], 0.05)  # mediana < 5 %


class IteracionTests(unittest.TestCase):
    def test_nodos_dentro_del_marco_y_termina(self):
        for clase in (FruchtermanReingold, BarnesHut):
            layout = clase(grafo_prueba(100), iteraciones=50, semilla=2)
            layout.ejecutar()
            self.assertTrue(layout.terminado())
            self.assertEqual(layout.iteracion, 50)
            self.assertFalse(layout.paso())
            for x, y in layout.posiciones():
                self.assertTrue(0 <= x <= layout.lado and 0 <= y <= layout.lado)

    def test_temperatura_se_enfria_hasta_el_minimo(self):
        layout = FruchtermanReingold(grafo_prueba(100), iteraciones=40, semilla=2)
        layout.ejecutar()
        self.assertAlmostEqual(layout.temperatura, layout.t_min, places=6)

    def test_aristas_mas_cortas_al_terminar(self):
        """El layout acerca a los nodos adyacentes respecto al inicio."""
        for clase in (FruchtermanReingold, BarnesHut):
            layout = clase(grafo_prueba(200), iteraciones=200, semilla=4)

            def promedio():
                return sum(math.hypot(layout.xs[u] - layout.xs[v],
                                      layout.ys[u] - layout.ys[v])
                           for u, v in layout.aristas) / len(layout.aristas)
            inicio = promedio()
            layout.ejecutar()
            self.assertLess(promedio(), inicio / 2)


if __name__ == "__main__":
    unittest.main()
