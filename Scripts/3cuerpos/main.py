import pygame
import sys

# Inicializar pygame
pygame.init()

# Crear una ventana de 800x600
ANCHO = 800
ALTO = 600
screen = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("El Problema de los 3 Cuerpos")

# Colores
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
AZUL = (0, 0, 255)
ROJO = (255, 0, 0)
VERDE = (0, 255, 0)

# Constante de gravedad
G = -10 # Ajusta este valor según sea necesario

# Fondo
def Fondo():
    espacio = 40
    for x in range(0, ANCHO, espacio):
        pygame.draw.line(screen, BLANCO, (x, 0), (x, ALTO))
    for y in range(0, ALTO, espacio):
        pygame.draw.line(screen, BLANCO, (0, y), (ANCHO, y))

# Clase Cuerpo
class Cuerpo:
    def __init__(self, masa, x, y, color):
        self.masa = masa       # Masa del cuerpo
        self.position = (x, y) # Posición
        self.velocity = (0, 0) # Velocidad
        self.color = color     # Color del cuerpo

    def dibujar(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.position[0]), int(self.position[1])), int(self.masa // 10))

    def actualizar_posicion(self, delta_t):
        # Actualizar posición conforme a la velocidad
        self.position = (self.position[0] + self.velocity[0] * delta_t,
                         self.position[1] + self.velocity[1] * delta_t)

# Crear Cuerpos
cuerpo1 = Cuerpo(100, 200, 200, AZUL)
cuerpo2 = Cuerpo(200, 400, 400, ROJO)
cuerpo3 = Cuerpo(300, 600, 200, VERDE)

# Main
time = pygame.time.Clock()
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Poner fondo al programa
    screen.fill(NEGRO)
    Fondo()

    # Dibujar cuerpos
    cuerpo1.dibujar(screen)
    cuerpo2.dibujar(screen)
    cuerpo3.dibujar(screen)

    # Calcular la fuerza gravitacional entre los cuerpos
    def calcular_fuerza(cuerpo_a, cuerpo_b):
        dx = cuerpo_a.position[0] - cuerpo_b.position[0]
        dy = cuerpo_a.position[1] - cuerpo_b.position[1]
        distancia = (dx ** 2 + dy ** 2) ** 0.5
        if distancia > 0:  # Evitar división por cero
            fuerza = (G * cuerpo_a.masa * cuerpo_b.masa) / (distancia ** 2)
            return fuerza * (dx / distancia), fuerza * (dy / distancia)  # Retornar componentes de la fuerza
        return 0, 0

    # Calcular y aplicar las fuerzas entre los cuerpos
    fx12, fy12 = calcular_fuerza(cuerpo1, cuerpo2)
    fx13, fy13 = calcular_fuerza(cuerpo1, cuerpo3)
    fx23, fy23 = calcular_fuerza(cuerpo2, cuerpo3)

    # Actualizar velocidades (simple integración)
    delta_t = 0.1  # Tiempo entre actualizaciones (puedes ajustarlo)
    cuerpo1.velocity = (cuerpo1.velocity[0] + (fx12 + fx13) / cuerpo1.masa * delta_t,
                        cuerpo1.velocity[1] + (fy12 + fy13) / cuerpo1.masa * delta_t)
    cuerpo2.velocity = (cuerpo2.velocity[0] + (-fx12 + fx23) / cuerpo2.masa * delta_t,
                        cuerpo2.velocity[1] + (-fy12 + fy23) / cuerpo2.masa * delta_t)
    cuerpo3.velocity = (cuerpo3.velocity[0] + (-fx13 - fx23) / cuerpo3.masa * delta_t,
                        cuerpo3.velocity[1] + (-fy13 - fy23) / cuerpo3.masa * delta_t)

    # Actualizar posiciones
    cuerpo1.actualizar_posicion(delta_t)
    cuerpo2.actualizar_posicion(delta_t)
    cuerpo3.actualizar_posicion(delta_t)

    # Actualizar la pantalla
    pygame.display.flip()

    # Limitar la velocidad a 60 fps
    time.tick(60)

# Cerrar pygame
pygame.quit()
sys.exit()
