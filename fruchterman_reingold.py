"""
Módulo que define la clase FruchtermanReingold, implementación del
algoritmo de disposición dirigida por fuerzas de T. Fruchterman y
E. Reingold (1991), "Graph drawing by force-directed placement".
"""

import math
import random


class FruchtermanReingold:
    """
    Calcula la disposición de un grafo con el algoritmo de
    Fruchterman y Reingold.

    Los nodos se colocan dentro de un marco cuadrado de lado `lado`
    (área A = lado^2). La distancia ideal entre nodos es
    ``k = C * sqrt(A / n)`` y en cada iteración:

    * cada arista (u, v) atrae a sus extremos con ``fa(d) = d^2 / k``;
    * cada par de nodos (adyacentes o no) se repele con
      ``fr(d) = k^2 / d``;
    * cada nodo se mueve en la dirección de su fuerza total, pero como
      máximo una distancia igual a la temperatura t, y no puede salir
      del marco;
    * la temperatura se enfría: empieza en lado / 10 y decae de forma
      geométrica hasta lado / 1000 en la última iteración.

    Además se agrega una fuerza de gravedad débil hacia el centro del
    marco, ``g * distancia``, como la opción "Gravity" de la
    implementación de Fruchterman-Reingold de Gephi. Sin ella, los nodos
    aislados (sin aristas) solo reciben repulsión, terminan en las
    esquinas del marco y el resto del grafo se ve diminuto en pantalla.
    Un nodo aislado queda a una distancia ~ k * sqrt(n / g) del centro.

    La atracción cuesta O(m), la gravedad O(n) y la repulsión O(n^2),
    porque se calcula entre todos los pares de nodos. La subclase BarnesHut reemplaza
    solo la repulsión por una aproximación O(n log n).

    Las posiciones se guardan en listas indexadas por el id del nodo
    (igual que en la clase Spring), que es lo que usa el Visualizador.
    """

    nombre = "Fruchterman-Reingold (1991)"
    prefijo_captura = "FR"

    def __init__(self, grafo, c: float = 0.2, iteraciones: int = 300,
                 semilla: int = None, gravedad: float = 0.25):
        """
        Inicializa el algoritmo con posiciones aleatorias.

        :param grafo: objeto Grafo (no dirigido) a disponer
        :param c: constante C de la distancia ideal k = C * sqrt(A / n).
                  Fruchterman y Reingold la fijan de forma experimental;
                  con C = 0.2 los grafos dejan de aplastarse contra las
                  paredes del marco (con C = 1 una malla de 500 nodos
                  deja ~250 nodos pegados al borde)
        :param iteraciones: número total de iteraciones
        :param semilla: semilla aleatoria para reproducir la disposición
        :param gravedad: intensidad g de la atracción hacia el centro del
                         marco (0 = Fruchterman-Reingold sin gravedad)
        """
        self.grafo = grafo
        self.gravedad = gravedad
        self.n = grafo.orden()
        self.iteraciones = iteraciones
        self.rng = random.Random(semilla)

        self.aristas = [(e.u.id, e.v.id) for e in grafo.obtener_aristas()
                        if e.u.id != e.v.id]

        # Marco de área A = lado^2 que crece con n para que k sea fijo
        self.lado = 10.0 * math.sqrt(max(self.n, 1))
        self.k = c * math.sqrt(self.lado * self.lado / max(self.n, 1))
        self.k2 = self.k * self.k

        # Enfriamiento geométrico de t0 a t_min en `iteraciones` pasos
        self.t0 = self.lado / 10.0
        self.t_min = self.lado / 1000.0
        self.enfriamiento = (self.t_min / self.t0) ** (1.0 / max(iteraciones, 1))

        self.reiniciar()

    def reiniciar(self):
        """
        Coloca los nodos en posiciones aleatorias dentro del marco y
        reinicia la temperatura y el contador de iteraciones. O(n).
        """
        self.xs = [self.rng.uniform(0, self.lado) for _ in range(self.n)]
        self.ys = [self.rng.uniform(0, self.lado) for _ in range(self.n)]
        self.temperatura = self.t0
        self.iteracion = 0
        self.desplazamiento = 0.0

    def terminado(self) -> bool:
        """
        :return: True si ya se ejecutaron todas las iteraciones
        """
        return self.iteracion >= self.iteraciones

    # ---------------------------------------------------------------- fuerzas

    def _repulsion(self, fx, fy):
        """
        Suma a (fx, fy) la repulsión fr(d) = k^2 / d entre todos los
        pares de nodos. Complejidad O(n^2).

        En componentes x e y: (dx / d) * (k^2 / d) = dx * k^2 / d^2.
        Los pares que coinciden exactamente en el mismo punto se
        omiten (no tienen dirección definida).

        :param fx: lista de fuerzas en x (se modifica)
        :param fy: lista de fuerzas en y (se modifica)
        """
        xs, ys, k2 = self.xs, self.ys, self.k2
        n = self.n
        for i in range(n):
            xi, yi = xs[i], ys[i]
            fxi = fyi = 0.0
            for j in range(i + 1, n):
                dx = xi - xs[j]
                dy = yi - ys[j]
                d2 = dx * dx + dy * dy
                if d2 > 0.0:
                    f = k2 / d2
                    fxi += dx * f
                    fyi += dy * f
                    fx[j] -= dx * f
                    fy[j] -= dy * f
            fx[i] += fxi
            fy[i] += fyi

    def _atraccion(self, fx, fy):
        """
        Suma a (fx, fy) la atracción fa(d) = d^2 / k de cada arista.
        Complejidad O(m).

        En componentes x e y: (dx / d) * (d^2 / k) = dx * d / k.

        :param fx: lista de fuerzas en x (se modifica)
        :param fy: lista de fuerzas en y (se modifica)
        """
        xs, ys, k = self.xs, self.ys, self.k
        for u, v in self.aristas:
            dx = xs[u] - xs[v]
            dy = ys[u] - ys[v]
            d = math.hypot(dx, dy)
            f = d / k
            fx[u] -= dx * f
            fy[u] -= dy * f
            fx[v] += dx * f
            fy[v] += dy * f

    def _gravedad(self, fx, fy):
        """
        Suma a (fx, fy) la gravedad g * (centro - posición) de cada nodo.
        Complejidad O(n).

        :param fx: lista de fuerzas en x (se modifica)
        :param fy: lista de fuerzas en y (se modifica)
        """
        g = self.gravedad
        if g == 0.0:
            return
        centro = self.lado / 2.0
        for i in range(self.n):
            fx[i] += g * (centro - self.xs[i])
            fy[i] += g * (centro - self.ys[i])

    def fuerzas(self):
        """
        Calcula la fuerza total (repulsión + atracción + gravedad) sobre
        cada nodo.

        :return: tupla de listas (fx, fy) indexadas por id de nodo
        """
        fx = [0.0] * self.n
        fy = [0.0] * self.n
        self._repulsion(fx, fy)
        self._atraccion(fx, fy)
        self._gravedad(fx, fy)
        return fx, fy

    # ------------------------------------------------------------ iteración

    def _limitar_al_marco(self, valor: float) -> float:
        """
        Mantiene una coordenada dentro del marco [0, lado]. Los nodos
        que chocan con una pared quedan a una distancia aleatoria muy
        pequeña de ella, para que dos nodos empujados a la misma
        esquina no terminen exactamente en el mismo punto.

        :return: coordenada dentro del marco
        """
        if valor < 0.0:
            return self.rng.uniform(0.0, 0.01 * self.k)
        if valor > self.lado:
            return self.lado - self.rng.uniform(0.0, 0.01 * self.k)
        return valor

    def paso(self) -> bool:
        """
        Ejecuta una iteración: calcula las fuerzas, mueve cada nodo como
        máximo una distancia igual a la temperatura y enfría el sistema.

        :return: True si se ejecutó la iteración, False si ya se habían
                 completado todas
        """
        if self.terminado():
            return False
        fx, fy = self.fuerzas()
        t = self.temperatura
        total = 0.0
        for i in range(self.n):
            largo = math.hypot(fx[i], fy[i])
            if largo > 0.0:
                paso = min(largo, t)
                self.xs[i] = self._limitar_al_marco(self.xs[i] + fx[i] / largo * paso)
                self.ys[i] = self._limitar_al_marco(self.ys[i] + fy[i] / largo * paso)
                total += paso
        self.desplazamiento = total / self.n if self.n else 0.0
        self.temperatura *= self.enfriamiento
        self.iteracion += 1
        return True

    def ejecutar(self):
        """
        Ejecuta todas las iteraciones restantes sin dibujar.
        """
        while self.paso():
            pass

    def posiciones(self):
        """
        :return: lista de tuplas (x, y) indexada por id de nodo
        """
        return list(zip(self.xs, self.ys))

    def info(self) -> str:
        """
        Texto con el estado del algoritmo que muestra el Visualizador.

        :return: cadena con la temperatura actual
        """
        return "t={:.2f}".format(self.temperatura)
