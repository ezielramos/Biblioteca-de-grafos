"""
Módulo que define la clase Generador_Grafo, la cual agrupa los
distintos modelos de generación de grafos (deterministas y
aleatorios) soportados por esta biblioteca: malla, Erdos-Renyi,
Gilbert, geográfico simple, Barabasi-Albert y Dorogovtsev-Mendes.
"""

from grafo import Grafo
from nodo import Nodo
from arista import Arista
import random

class Generador_Grafo:
    """
    Agrupa los distintos algoritmos de generación de grafos
    disponibles en la biblioteca.
 
    Cada método construye y devuelve una nueva instancia de Grafo
    según el modelo correspondiente, y no depende de estado propio
    de la instancia de Generador_Grafo.
    """

    def grafoMalla(self, m, n, dirigido=False):
        """
        Genera grafo de malla
        :param m: número de columnas (> 1)
        :param n: número de filas (> 1)
        :param dirigido: el grafo es dirigido?
        :return: grafo generado
        """
        orden = n*m
        G = Grafo(orden, dirigido)
        for i in range(orden - 1):
            x = Nodo(i)
            y = Nodo(i + 1)
            z = Nodo(i + m)
            if i % m != m - 1:
                G.agregar_arista(Arista(x, y, weight = round(random.uniform(1, 100), 2) ))
            if i + m < orden:
                G.agregar_arista(Arista(x, z, weight = round(random.uniform(1, 100), 2) ))
        return G

    def grafoErdosRenyi(self, n, m, dirigido=False):
        """
        Genera grafo aleatorio con el modelo Erdos-Renyi
        :param n: número de nodos (> 0)
        :param m: número de aristas (>= n-1)
        :param dirigido: el grafo es dirigido?
        :return: grafo generado
        """
        m = min(m, int((n*(n-1))/2))
        G = Grafo(n, dirigido=dirigido)
        aristas_uniformes = set()
        nodos_ids = [i for i in range(n)]
        while len(aristas_uniformes) < m:
            nodos = random.sample(nodos_ids, k = 2)
            par1 = (nodos[0], nodos[1])
            par2 = (nodos[1], nodos[0])
            if not (par1 in aristas_uniformes or par2 in aristas_uniformes):
                aristas_uniformes.add(par1)
        for e in aristas_uniformes:
            nodo1 = Nodo(e[0])
            nodo2 = Nodo(e[1])
            arista = Arista(nodo1, nodo2, weight = round(random.uniform(1, 100), 2) )
            G.agregar_arista(arista)
        return G

    def grafoGilbert(self, n, p, dirigido=False):
        """
        Genera grafo aleatorio con el modelo Gilbert
        :param n: número de nodos (> 0)
        :param p: probabilidad de crear una arista (0, 1)
        :param dirigido: el grafo es dirigido?
        :return: grafo generado
        """
        G = Grafo(n, dirigido=dirigido)
        nodos = random.sample(range(n), n)
        for i in range(n - 1):
            for j in range(i + 1, n):
                nodo1 = nodos[i]
                nodo2 = nodos[j]
                if random.random() < p:
                    G.agregar_arista(Arista(Nodo(nodo1), Nodo(nodo2), weight = round(random.uniform(1, 100), 2) ))
        return G

    def grafoGeografico(self, n, r, dirigido=False):
        """
        Genera grafo aleatorio con el modelo geográfico simple
        :param n: número de nodos (> 0)
        :param r: distancia máxima para crear un nodo (0, 1)
        :param dirigido: el grafo es dirigido?
        :return: grafo generado
        """
        G = Grafo(n, dirigido)
        coordenadas = [ (random.uniform(0, 1), random.uniform(0, 1)) for _ in range(n)]
        for i in range(n - 1):
            for j in range(i + 1, n):
                x_i = coordenadas[i][0]
                y_i = coordenadas[i][1]
                x_j = coordenadas[j][0]
                y_j = coordenadas[j][1]
                distancia = ((x_i - x_j) ** 2 + (y_i - y_j) ** 2) ** 0.5
                if distancia <= r:
                    G.agregar_arista(Arista(Nodo(i), Nodo(j), weight = round(random.uniform(1, 100), 2) ))
        return G

    def grafoBarabasiAlbert(self, n, d, dirigido=False):
        """
        Genera grafo aleatorio con el modelo Barabasi-Albert (conexión
        preferencial).

        Se parte de un grafo completo con d nodos. Cada nodo nuevo se
        conecta con d nodos distintos ya existentes, elegidos con
        probabilidad proporcional a su grado: en la lista de frecuencias
        cada nodo aparece una vez por cada arista que tiene, así que los
        nodos con más aristas tienen más probabilidad de recibir nuevas
        (se forman "hubs").

        :param n: número de nodos (> d)
        :param d: número de aristas que agrega cada nodo nuevo (>= 1)
        :param dirigido: el grafo es dirigido?
        :return: grafo generado
        """
        G = Grafo(n, dirigido)
        lista_frecuencia_vertices = []

        # grafo inicial completo con d nodos (si d == 1, un solo nodo)
        for i in range(d - 1):
            for j in range(i + 1, d):
                G.agregar_arista(Arista(Nodo(i), Nodo(j), weight = round(random.uniform(1, 100), 2)  ))
                lista_frecuencia_vertices.append(i)
                lista_frecuencia_vertices.append(j)
        if not lista_frecuencia_vertices:
            lista_frecuencia_vertices.append(0)

        for i in range(max(d, 1), n):
            adyacentes = set()
            while len(adyacentes) < min(d, i):
                adyacentes.add(random.choice(lista_frecuencia_vertices))
            for ady in adyacentes:
                G.agregar_arista(Arista(Nodo(i), Nodo(ady), weight = round(random.uniform(1, 100), 2)  ))
                lista_frecuencia_vertices.append(i)
                lista_frecuencia_vertices.append(ady)

        return G

    def grafoDorogovtsevMendes(self, n, dirigido=False):
        """
        Genera grafo aleatorio con el modelo Dorogovtsev-Mendes
        :param n: número de nodos (≥ 3)
        :param dirigido: el grafo es dirigido?
        :return: grafo generado
        """
        G = Grafo(n, dirigido)

        G.agregar_arista(Arista(Nodo(0), Nodo(1), weight = round(random.uniform(1, 100), 2) ))
        G.agregar_arista(Arista(Nodo(0), Nodo(2), weight = round(random.uniform(1, 100), 2) ))
        G.agregar_arista(Arista(Nodo(1), Nodo(2), weight = round(random.uniform(1, 100), 2) ))
        lista_aristas = [(0,1), (0,2), (1,2)]

        for i in range(3, n):
            e = random.sample(lista_aristas, 1)[0]
            nod1 = e[0]
            nod2 = e[1]
            G.agregar_arista(Arista(Nodo(i), Nodo(nod1), weight = round(random.uniform(1, 100), 2)  ))
            G.agregar_arista(Arista(Nodo(i), Nodo(nod2), weight = round(random.uniform(1, 100), 2) ))
            lista_aristas.append((i, nod1))
            lista_aristas.append((i, nod2))

        return G


            


