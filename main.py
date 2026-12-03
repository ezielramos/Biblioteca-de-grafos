"""
Script principal de los Proyectos 5 y 6: disposición de grafos.

Genera un grafo con alguno de los 6 modelos de Generador_Grafo y anima
con pygame su disposición calculada con uno de tres algoritmos:

    spring  Spring de P. Eades (1984)                      (Proyecto 5)
    fr      Fruchterman y Reingold (1991), O(n^2)          (Proyecto 6)
    bh      Fruchterman-Reingold con la optimización de
            Barnes y Hut (1986), O(n log n)                (Proyecto 6)

Uso:
    python main.py                                  # menú interactivo
    python main.py malla 100 --algoritmo fr         # modelo, nodos y algoritmo
    python main.py gilbert 500 --algoritmo bh --theta 0.8 --semilla 7
    python main.py --todos --algoritmo bh           # 12 capturas sin animar

Modelos: malla, erdosrenyi, gilbert, geografico, barabasialbert,
dorogovtsevmendes. Tamaños: 100 y 500.

Controles de la ventana: ESPACIO pausa, S captura, R reinicia,
Q muestra el QuadTree (bh), ESC sale.
"""

import argparse
import os
import random
from generadores_grafos import Generador_Grafo
from spring import Spring
from fruchterman_reingold import FruchtermanReingold
from barnes_hut import BarnesHut
from visualizador import Visualizador

GG = Generador_Grafo()

# Parámetros de cada modelo para 100 y 500 nodos. Se eligieron grafos
# poco densos (grado promedio ~4) para que el dibujo sea legible.
MODELOS = {
    "malla": ("Malla", {
        100: ("m=10, n=10", lambda: GG.grafoMalla(10, 10)),
        500: ("m=25, n=20", lambda: GG.grafoMalla(25, 20)),
    }),
    "erdosrenyi": ("Erdos-Renyi", {
        100: ("m=200", lambda: GG.grafoErdosRenyi(100, 200)),
        500: ("m=1000", lambda: GG.grafoErdosRenyi(500, 1000)),
    }),
    "gilbert": ("Gilbert", {
        100: ("p=0.05", lambda: GG.grafoGilbert(100, 0.05)),
        500: ("p=0.01", lambda: GG.grafoGilbert(500, 0.01)),
    }),
    "geografico": ("Geografico simple", {
        100: ("r=0.18", lambda: GG.grafoGeografico(100, 0.18)),
        500: ("r=0.07", lambda: GG.grafoGeografico(500, 0.07)),
    }),
    "barabasialbert": ("Barabasi-Albert", {
        100: ("d=2", lambda: GG.grafoBarabasiAlbert(100, 2)),
        500: ("d=2", lambda: GG.grafoBarabasiAlbert(500, 2)),
    }),
    "dorogovtsevmendes": ("Dorogovtsev-Mendes", {
        100: ("", lambda: GG.grafoDorogovtsevMendes(100)),
        500: ("", lambda: GG.grafoDorogovtsevMendes(500)),
    }),
}

# Algoritmos disponibles: (clase, carpeta de capturas, iteraciones por tamaño).
# Spring (Eades): M = 100 para ~30 nodos en el artículo; los grafos más
# grandes necesitan más iteraciones para estabilizarse.
# FR y BH: la temperatura se enfría en ese número de iteraciones.
ALGORITMOS = {
    "spring": (Spring, os.path.join("Proyecto_5_archivos", "capturas"),
               {100: 300, 500: 800}),
    "fr": (FruchtermanReingold, os.path.join("Proyecto_6_archivos", "capturas"),
           {100: 300, 500: 500}),
    "bh": (BarnesHut, os.path.join("Proyecto_6_archivos", "capturas"),
           {100: 300, 500: 500}),
}


def crear_visualizador(modelo: str, n: int, algoritmo: str = "spring",
                       iteraciones: int = None, semilla: int = None,
                       theta: float = 1.0) -> Visualizador:
    """
    Genera el grafo del modelo y tamaño indicados y prepara su
    visualización con el algoritmo elegido.

    :param modelo: clave del modelo (ver MODELOS)
    :param n: número de nodos (100 o 500)
    :param algoritmo: clave del algoritmo (ver ALGORITMOS)
    :param iteraciones: número de iteraciones (por defecto según n)
    :param semilla: semilla aleatoria para reproducir grafo y layout
    :param theta: umbral de Barnes-Hut (solo para "bh")
    :return: Visualizador listo para ejecutarse
    """
    nombre, tamanos = MODELOS[modelo]
    parametros, generar = tamanos[n]
    clase, carpeta, por_defecto = ALGORITMOS[algoritmo]
    if semilla is not None:
        random.seed(semilla)
    grafo = generar()

    opciones = {"iteraciones": iteraciones or por_defecto[n], "semilla": semilla}
    if algoritmo == "bh":
        opciones["theta"] = theta
    layout = clase(grafo, **opciones)

    titulo = "{} {}".format(nombre, parametros).strip()
    captura = "{}_{}_Nodos={}".format(clase.prefijo_captura,
                                      nombre.replace(" ", "_"), n)
    return Visualizador(layout, titulo, carpeta, captura)


def todas_las_capturas(algoritmo: str, semilla: int = None,
                       theta: float = 1.0):
    """
    Calcula el layout de los 12 grafos (6 modelos x 2 tamaños) con el
    algoritmo indicado, sin animar, y guarda una captura de cada uno.

    :param algoritmo: clave del algoritmo (ver ALGORITMOS)
    :param semilla: semilla aleatoria para reproducir los resultados
    :param theta: umbral de Barnes-Hut (solo para "bh")
    """
    for modelo in MODELOS:
        for n in (100, 500):
            visualizador = crear_visualizador(modelo, n, algoritmo,
                                              semilla=semilla, theta=theta)
            print("Captura guardada:", visualizador.captura_final())


def menu():
    """
    Pregunta al usuario el algoritmo, el modelo y el tamaño del grafo.

    :return: tupla (algoritmo, modelo, n)
    """
    algoritmos = list(ALGORITMOS)
    print("Disposición de grafos con pygame")
    for i, clave in enumerate(algoritmos, start=1):
        print("  {}: {}".format(i, ALGORITMOS[clave][0].nombre))
    opcion = input("Algoritmo (1-{}): ".format(len(algoritmos))).strip()
    algoritmo = algoritmos[int(opcion) - 1]

    modelos = list(MODELOS)
    for i, clave in enumerate(modelos, start=1):
        print("  {}: {}".format(i, MODELOS[clave][0]))
    opcion = input("Modelo (1-{}): ".format(len(modelos))).strip()
    modelo = modelos[int(opcion) - 1]
    n = int(input("Nodos (100 o 500): ").strip())
    return algoritmo, modelo, n


def main():
    """
    Punto de entrada: interpreta los argumentos y ejecuta la animación.
    """
    parser = argparse.ArgumentParser(
        description="Disposición de grafos: Spring, Fruchterman-Reingold "
                    "y Barnes-Hut")
    parser.add_argument("modelo", nargs="?", choices=list(MODELOS))
    parser.add_argument("nodos", nargs="?", type=int, choices=[100, 500])
    parser.add_argument("--algoritmo", choices=list(ALGORITMOS),
                        default="spring",
                        help="spring (P5), fr o bh (P6); por defecto spring")
    parser.add_argument("--iteraciones", type=int, default=None,
                        help="número de iteraciones")
    parser.add_argument("--semilla", type=int, default=None,
                        help="semilla aleatoria")
    parser.add_argument("--theta", type=float, default=1.0,
                        help="umbral de Barnes-Hut (solo bh), por defecto 1.0")
    parser.add_argument("--todos", action="store_true",
                        help="guarda las 12 capturas del algoritmo sin animar")
    args = parser.parse_args()

    if args.todos:
        todas_las_capturas(args.algoritmo, args.semilla, args.theta)
        return

    if args.modelo and args.nodos:
        algoritmo, modelo, n = args.algoritmo, args.modelo, args.nodos
    else:
        algoritmo, modelo, n = menu()
    crear_visualizador(modelo, n, algoritmo, args.iteraciones,
                       args.semilla, args.theta).ejecutar()


if __name__ == "__main__":
    main()
