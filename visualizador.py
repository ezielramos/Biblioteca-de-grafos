"""
Módulo que define la clase Visualizador, encargada de mostrar con
pygame la animación de un algoritmo de disposición (Spring,
Fruchterman-Reingold o Barnes-Hut) iteración por iteración.
"""

import os
import pygame

# Colores (R, G, B)
FONDO = (15, 17, 26)
ARISTA = (90, 100, 130)
NODO = (240, 180, 60)
BORDE_NODO = (255, 255, 255)
TEXTO = (220, 220, 220)
REGION = (60, 110, 90)


class Visualizador:
    """
    Ventana de pygame que anima la disposición calculada por un
    algoritmo de layout.

    El layout puede ser cualquier objeto con los atributos ``xs``,
    ``ys``, ``aristas``, ``n``, ``iteracion``, ``iteraciones`` y
    ``nombre`` y los métodos ``paso()``, ``terminado()``,
    ``reiniciar()`` y ``ejecutar()`` (Spring, FruchtermanReingold y
    BarnesHut cumplen con esto).

    En cada cuadro ejecuta una iteración del algoritmo y dibuja el grafo
    escalado para que quepa en la ventana. Atiende los eventos de la
    ventana en cada cuadro para que el sistema operativo no la marque
    como "No responde".

    Controles:
        ESPACIO  pausa / reanuda
        S        guarda una captura de pantalla (.png)
        R        reinicia con nuevas posiciones aleatorias
        Q        muestra / oculta las regiones del QuadTree (Barnes-Hut)
        ESC      cierra la ventana
    """

    def __init__(self, layout, titulo: str, carpeta_capturas: str,
                 nombre_captura: str, ancho: int = 1000, alto: int = 800,
                 fps: int = 15):
        """
        Inicializa la ventana.

        :param layout: objeto con el grafo y el estado del layout
                       (Spring, FruchtermanReingold o BarnesHut)
        :param titulo: texto que se muestra en la ventana y en pantalla
        :param carpeta_capturas: carpeta donde se guardan las capturas
        :param nombre_captura: nombre base (sin extensión) de la captura
        :param ancho: ancho de la ventana en píxeles
        :param alto: alto de la ventana en píxeles
        :param fps: cuadros (iteraciones) por segundo como máximo
        """
        self.layout = layout
        self.titulo = titulo
        self.carpeta_capturas = carpeta_capturas
        self.nombre_captura = nombre_captura
        self.ancho, self.alto = ancho, alto
        self.fps = fps
        self.margen = 40
        self.pausado = False
        self.mostrar_quadtree = False
        self.radio_nodo = 6 if layout.n <= 150 else 4
        self.mensaje = ""

    def _transformacion(self):
        """
        Calcula la escala y el desplazamiento que convierten las
        posiciones del layout (unidades abstractas) a píxeles, de modo
        que el grafo completo quepa en la ventana conservando la
        proporción y quede centrado.

        :return: función que recibe (x, y) y devuelve (px, py) enteros
        """
        xs, ys = self.layout.xs, self.layout.ys
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        alto_util = self.alto - 2 * self.margen - 30  # espacio para el texto
        ancho_util = self.ancho - 2 * self.margen
        escala = min(ancho_util / max(max_x - min_x, 1e-9),
                     alto_util / max(max_y - min_y, 1e-9))
        off_x = self.margen + (ancho_util - (max_x - min_x) * escala) / 2
        off_y = self.margen + 30 + (alto_util - (max_y - min_y) * escala) / 2

        def a_pantalla(x, y):
            return (int(off_x + (x - min_x) * escala),
                    int(off_y + (y - min_y) * escala))
        a_pantalla.escala = escala
        return a_pantalla

    def _dibujar_quadtree(self, a_pantalla):
        """
        Dibuja las regiones del QuadTree de la última iteración, si el
        layout tiene uno (solo BarnesHut).

        :param a_pantalla: función de conversión a píxeles
        """
        arbol = getattr(self.layout, "quadtree", None)
        if arbol is None:
            return
        for x0, y0, lado in arbol.regiones():
            px, py = a_pantalla(x0, y0)
            tam = max(int(lado * a_pantalla.escala), 1)
            pygame.draw.rect(self.pantalla, REGION, (px, py, tam, tam), 1)

    def dibujar(self):
        """
        Dibuja aristas, nodos y la información del estado actual.
        """
        self.pantalla.fill(FONDO)
        s = self.layout
        if s.n:
            a_pantalla = self._transformacion()
            if self.mostrar_quadtree:
                self._dibujar_quadtree(a_pantalla)
            pos = [a_pantalla(x, y) for x, y in zip(s.xs, s.ys)]

            for u, v in s.aristas:
                pygame.draw.line(self.pantalla, ARISTA, pos[u], pos[v], 1)

            r = self.radio_nodo
            for p in pos:
                pygame.draw.circle(self.pantalla, BORDE_NODO, p, r)
                pygame.draw.circle(self.pantalla, NODO, p, r - 1)

        estado = "terminado" if s.terminado() else ("pausa" if self.pausado else "")
        extra = s.info() if hasattr(s, "info") else ""
        info = "{}  |  n={} m={}  |  iteración {}/{}  {}  {}".format(
            self.titulo, s.n, len(s.aristas), s.iteracion, s.iteraciones,
            extra, estado)
        self.pantalla.blit(self.fuente.render(info, True, TEXTO), (12, 10))
        if self.mensaje:
            img = self.fuente.render(self.mensaje, True, TEXTO)
            self.pantalla.blit(img, (12, self.alto - 28))
        pygame.display.flip()

    def capturar(self):
        """
        Guarda la imagen actual de la ventana como PNG en la carpeta de
        capturas.

        :return: ruta del archivo guardado
        """
        os.makedirs(self.carpeta_capturas, exist_ok=True)
        ruta = os.path.join(self.carpeta_capturas, self.nombre_captura + ".png")
        pygame.image.save(self.pantalla, ruta)
        self.mensaje = "Captura guardada: " + ruta
        return ruta

    def _eventos(self) -> bool:
        """
        Atiende los eventos de la ventana (cerrar y teclado).

        :return: False si el usuario cerró la ventana, True en otro caso
        """
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return False
                if evento.key == pygame.K_SPACE:
                    self.pausado = not self.pausado
                elif evento.key == pygame.K_s:
                    self.capturar()
                elif evento.key == pygame.K_r:
                    self.layout.reiniciar()
                    self.mensaje = ""
                elif evento.key == pygame.K_q:
                    self.mostrar_quadtree = not self.mostrar_quadtree

        return True

    def abrir(self):
        """
        Inicializa pygame y crea la ventana y la fuente del texto.
        """
        pygame.init()
        self.pantalla = pygame.display.set_mode((self.ancho, self.alto))
        pygame.display.set_caption(self.layout.nombre + " - " + self.titulo)
        self.fuente = pygame.font.SysFont("consolas", 18)

    def captura_final(self):
        """
        Ejecuta todas las iteraciones sin animar, dibuja el resultado
        final y guarda la captura. Útil para generar las capturas de
        todos los modelos de una sola vez.

        :return: ruta del archivo guardado
        """
        self.abrir()
        self.layout.ejecutar()
        self.dibujar()
        ruta = self.capturar()
        pygame.quit()
        return ruta

    def ejecutar(self):
        """
        Abre la ventana y anima el algoritmo: una iteración por cuadro
        hasta completar todas las iteraciones. La ventana permanece
        abierta (y respondiendo) hasta que el usuario la cierre.
        """
        self.abrir()
        reloj = pygame.time.Clock()

        corriendo = True
        while corriendo:
            corriendo = self._eventos()
            if not self.pausado:
                self.layout.paso()
            self.dibujar()
            reloj.tick(self.fps)

        pygame.quit()
