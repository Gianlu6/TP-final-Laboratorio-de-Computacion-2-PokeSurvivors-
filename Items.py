import pygame
from abc import abstractmethod
from Clases_Abs import Entidad
import constantes
import random
import functools


#Clase base de todos los items, es abstracta porque Entidad ya hereda de ABC
class Item(Entidad):
    recolectados = 0        #Atributo de clase, cuento cuantos items se agarraron en la partida

    def __init__(self, x, y, grupo):
        super().__init__(x, y, Item.cargar_sprite(self.RUTA_SPRITE, self.COLOR), grupo)

    #Lo uso para poner el contador en cero cuando arranca una partida nueva
    @classmethod
    def reiniciar_contador(cls):
        cls.recolectados = 0

    #Cada item hace algo distinto al agarrarlo, por eso lo defino en las subclases
    @abstractmethod
    def aplicar_efecto(self, personaje):
        pass

    #Si Pikachu toca el item le aplico el efecto y lo saco del mapa
    def intentar_recoger(self, personaje):
        if self.rect.colliderect(personaje.rect):
            self.aplicar_efecto(personaje)      #Polimorfismo: no me importa que item es, cada uno sabe su efecto
            self.kill()
            Item.recolectados += 1

    #Dibujo un circulo de color como sprite, no necesita self asi que es estatico
    @staticmethod
    def crear_sprite(color):
        superficie = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(superficie, color, (15, 15), 15)
        return superficie

    @staticmethod 
    def cargar_sprite(ruta, color):
        try:
            superficie = pygame.image.load(ruta).convert_alpha()
            #superficie.fill(color, special_flags=pygame.BLEND_RGBA_MULT)
        except FileNotFoundError:
            return Item.crear_sprite(color)
        return superficie

#La baya cura vida
class Baya(Item):
    CURACION = 50
    COLOR = constantes.ROJO
    RUTA_SPRITE = "sprites/oran_berry.png"

    def aplicar_efecto(self, personaje):
        personaje.curar_vida(self.CURACION)


#El caramelo raro da experiencia
class CarameloRaro(Item):
    CANTIDAD = 50
    COLOR = constantes.VERDE
    RUTA_SPRITE = "sprites/rare_candy.png"

    def aplicar_efecto(self, personaje):
        personaje.ganar_xp(self.CANTIDAD)


#La moneda suma puntos
class Moneda(Item):
    PUNTOS = 10
    COLOR = constantes.AMARILLO
    RUTA_SPRITE = "sprites/amulet_coin.png"
    
    def aplicar_efecto(self, personaje):
        personaje.puntos += self.PUNTOS

# FIN CLASES


#Decorador parametrico: la funcion decorada solo se ejecuta con cierta probabilidad
#Tiene 3 niveles: el primero recibe el parametro, el segundo la funcion y el tercero los argumentos
def con_probabilidad(prob):
    def decorador(funcion):
        @functools.wraps(funcion)       #Para que la funcion decorada conserve su nombre
        def envoltura(*args, **kwargs):
            if random.random() < prob:      #random() da un numero entre 0 y 1
                return funcion(*args, **kwargs)
            else:
                return None     #Si no toca, no se crea nada
        return envoltura
    return decorador


#Cuando muere un enemigo hay 25% de chance de que suelte un item al azar
@con_probabilidad(0.25)
def soltar_item(x, y, grupo):
    item = random.choice([Baya, CarameloRaro, Moneda])
    return item(x, y, grupo)