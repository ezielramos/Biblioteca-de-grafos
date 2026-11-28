"""
Script principal del Proyecto 5: disposición de grafos - parte I.

Genera un grafo con alguno de los 6 modelos de Generador_Grafo y anima
con pygame su disposición calculada mediante el algoritmo de resortes
(Spring) de P. Eades (1984). Cada iteración cuesta O(m + n).

Uso:
    python main.py                  # menú interactivo
    python main.py malla 100        # modelo y número de nodos
    python main.py gilbert 500 --iteraciones 1000 --semilla 7
    python main.py --todos          # guarda las 12 capturas sin animar

Modelos: malla, erdosrenyi, gilbert, geografico, barabasialbert,
dorogovtsevmendes. Tamaños: 100 y 500.

Controles de la ventana: ESPACIO pausa, S captura, R reinicia, ESC sale.
"""

import argparse
import os
import random
from generadores_grafos import Generador_Grafo
from spring import Spring
from visualizador import Visualizador

CARPETA_CAPTURAS = os.path.join("Proyecto_5_archivos", "capturas")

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

# Iteraciones M por tamaño: Eades usa M = 100 para grafos de ~30 nodos;
# los grafos más grandes necesitan más iteraciones para estabilizarse.
ITERACIONES = {100: 300, 500: 800}


def crear_visualizador(modelo: str, n: int, iteraciones: int = None,
                       semilla: int = None) -> Visualizador:
    """
    Genera el grafo del modelo y tamaño indicados y prepara su
    visualización.

    :param modelo: clave del modelo (ver MODELOS)
    :param n: número de nodos (100 o 500)
    :param iteraciones: número de iteraciones M (por defecto según n)
    :param semilla: semilla aleatoria para reproducir grafo y layout
    :return: Visualizador listo para ejecutarse
    """
    nombre, tamanos = MODELOS[modelo]
    parametros, generar = tamanos[n]
    if semilla is not None:
        random.seed(semilla)
    grafo = generar()
    spring = Spring(grafo, iteraciones=iteraciones or ITERACIONES[n],
                    semilla=semilla)
    titulo = "{} {}".format(nombre, parametros).strip()
    captura = "Spring_{}_Nodos={}".format(nombre.replace(" ", "_"), n)
    return Visualizador(spring, titulo, CARPETA_CAPTURAS, captura)


def todas_las_capturas(semilla: int = None):
    """
    Calcula el layout de los 12 grafos (6 modelos x 2 tamaños) sin
    animar y guarda una captura de cada uno.

    :param semilla: semilla aleatoria para reproducir los resultados
    """
    for modelo in MODELOS:
        for n in (100, 500):
            ruta = crear_visualizador(modelo, n, semilla=semilla).captura_final()
            print("Captura guardada:", ruta)


def menu():
    """
    Pregunta al usuario el modelo y el tamaño del grafo.

    :return: tupla (modelo, n)
    """
    claves = list(MODELOS)
    print("Proyecto 5 - Disposición de grafos con Spring (Eades 1984)")
    for i, clave in enumerate(claves, start=1):
        print("  {}: {}".format(i, MODELOS[clave][0]))
    opcion = input("Modelo (1-{}): ".format(len(claves))).strip()
    modelo = claves[int(opcion) - 1]
    n = int(input("Nodos (100 o 500): ").strip())
    return modelo, n


def main():
    """
    Punto de entrada: interpreta los argumentos y ejecuta la animación.
    """
    parser = argparse.ArgumentParser(
        description="Disposición de grafos con el algoritmo Spring de Eades")
    parser.add_argument("modelo", nargs="?", choices=list(MODELOS))
    parser.add_argument("nodos", nargs="?", type=int, choices=[100, 500])
    parser.add_argument("--iteraciones", type=int, default=None,
                        help="número de iteraciones M")
    parser.add_argument("--semilla", type=int, default=None,
                        help="semilla aleatoria")
    parser.add_argument("--todos", action="store_true",
                        help="guarda las 12 capturas sin animar")
    args = parser.parse_args()

    if args.todos:
        todas_las_capturas(args.semilla)
        return

    if args.modelo and args.nodos:
        modelo, n = args.modelo, args.nodos
    else:
        modelo, n = menu()
    crear_visualizador(modelo, n, args.iteraciones,
                       args.semilla).ejecutar()


if __name__ == "__main__":
    main()
