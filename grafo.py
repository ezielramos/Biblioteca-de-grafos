"""
Módulo que define la clase Grafo, estructura central de la biblioteca
para describir grafos dirigidos y no dirigidos y agregar aristas.
"""

from nodo import Nodo
from arista import Arista

class Grafo:
    """
    Representa un grafo mediante una lista de adyacencia.
 
    Internamente almacena, para cada nodo (identificado por un id
    entero entre 0 y n-1), la lista de nodos vecinos alcanzables
    desde él. El grafo puede ser dirigido o no dirigido según el
    parámetro `dirigido` recibido en el constructor.
    """

    def __init__(self, n:int, dirigido:bool=False, lista_nodos=None):
        """
        Inicializa la clase grafo.
 
        :param n: cantidad de nodos que tendrá el grafo (orden del
                  grafo). Se crean automáticamente los nodos con id
                  de 0 a n-1
        :param dirigido: indica si el grafo es dirigido (True) o no
                         dirigido (False). Por defecto es False
        """

        self.lista_adyacencia = [[] for i in range(n)]
        self.n = n
        self.m = 0
        self.dirigido = dirigido
        if lista_nodos == None:
            self.lista_nodos = [Nodo(i) for i in range(n)]
        else:
            self.lista_nodos = lista_nodos

    def agregar_arista(self, e: Arista):
        """
        Agrega una arista al grafo.
 
        Si el grafo no es dirigido, la arista se agrega en ambos
        sentidos (u -> v y v -> u) en la lista de adyacencia. Si es
        dirigido, solo se agrega en el sentido u -> v.
 
        :param e: arista a agregar, con nodo de origen (u) y
                  nodo de destino (v)
        """
        self.lista_adyacencia[e.u.id].append( (e.weight, e.v) )
        if not self.dirigido:
            self.lista_adyacencia[e.v.id].append( (e.weight , e.u) )
        self.m += 1

    def cant_aristas(self):
        """
        Devuelve la cantidad de aristas actuales del grafo.
 
        :return: número entero de aristas agregadas al grafo
        """
        return self.m

    def orden(self):
        """
        Devuelve el orden del grafo, es decir, su cantidad de nodos.
 
        :return: número entero de nodos del grafo
        """
        return self.n

    def obtener_aristas(self):
        """
        Obtiene la lista de aristas del grafo a partir de la lista
        de adyacencia.
 
        En un grafo no dirigido, cada arista {i, j} se reporta una
        única vez (cuando el nodo vecino tiene un id mayor al del
        nodo actual), evitando así reportarla dos veces. En un
        grafo dirigido, se reportan todas las conexiones tal como
        fueron agregadas.
 
        :return: lista de objetos Arista presentes en el grafo
        """
        aristas = []
        for i in range(self.n):
            for w, nod in self.lista_adyacencia[i]:
                if self.dirigido:
                    aristas.append(Arista(self.lista_nodos[i], nod, w))
                elif nod.id > i:
                    aristas.append(Arista(self.lista_nodos[i], nod, w))
        return aristas
