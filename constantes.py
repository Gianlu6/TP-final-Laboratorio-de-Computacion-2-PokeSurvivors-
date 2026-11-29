#Resolución
import pygame, sys
import math
import random
from itertools import combinations

pygame.font.init()

class Tipo():
    def __init__(self,nombre,inmune,atq_poco_eficaz,muy_eficaz):
        self.__nombre = nombre
        self.__inmune = inmune
        self.__atq_poco_eficaz = atq_poco_eficaz
        self.__atq_muy_eficaz = muy_eficaz
    @property
    def nombre (self):
        return self.__nombre
    @property
    def inmune (self):
        return self.__inmune
    @property
    def atq_poco_eficaz (self):
        return self.__atq_poco_eficaz
    @property
    def atq_muy_eficaz (self):
        return self.__atq_muy_eficaz

    #Recibe el tipo de pokemon que es el target y devuelve la eficiencia de su ataque
    def calcularEfectividad(self, tipoObjetivo):
        if tipoObjetivo.nombre in self.inmune:
            return float(0.0)
        elif tipoObjetivo.nombre in self.atq_poco_eficaz:
            return float(0.5)
        elif tipoObjetivo.nombre in self.__atq_muy_eficaz:
            return float(2.0)
        else:
            return float(1.0)


WIDTH, HEIGHT = 1080, 720    #Resolucion de ventana
VELOCIDAD_PERSONAJE = 3.50


#Colores Básico (Tupla de valores RGB 8 bits, 0-255)
AZUL = (0,0,255)
ROJO = (255,0,0)
VERDE_OSCURO = (69, 139, 0)
VERDE = (0,255,0)
BLANCO = (255,255,255)
NEGRO = (0,0,0)
AMARILLO = (255,255,0)

VENTANA = pygame.display.set_mode((WIDTH, HEIGHT))
FUENTE = pygame.font.SysFont("Arial", 30)
FUENTE_POKEMON1 = pygame.font.Font("recursos\Pokemon Hollow.ttf",30)
FUENTE_POKEMON2 = pygame.font.Font("recursos\Pokemon Solid.ttf",30)
FUENTE_DANIO = pygame.font.Font("recursos\Pokemon Solid.ttf",16)    #La misma poke fuente pero mas chica

COEFICIENTE_ESCALA = 0.3

def mostrar_texto(texto, fuente, color, x, y):
    img = fuente.render(texto, True, color)
    VENTANA.blit(img, (x, y))
    
def colision_solida(entidad_a, obj_solido):
    caja = obj_solido.hitbox
    if not entidad_a.rect.colliderect(caja):
        return

    overlap_x = min(entidad_a.rect.right, caja.right) - max(entidad_a.rect.left, caja.left)
    overlap_y = min(entidad_a.rect.bottom, caja.bottom) - max(entidad_a.rect.top, caja.top)

    # se corrige el eje donde el solapamiento es menor
    if overlap_x < overlap_y:
        if entidad_a.rect.centerx < caja.centerx:
            entidad_a.x -= overlap_x
        else:
            entidad_a.x += overlap_x
    else:
        if entidad_a.rect.centery < caja.centery:
            entidad_a.y -= overlap_y
        else:
            entidad_a.y += overlap_y

    entidad_a.rect.center = (entidad_a.x, entidad_a.y)
     
def colision_empuje(entidad_a, entidad_b):   
    if not entidad_a.rect.colliderect(entidad_b.rect):
        return #si no hay colision no hace nada
    #donde se superpone cada eje
    overlap_x = min(entidad_a.rect.right, entidad_b.rect.right) - max(entidad_a.rect.left, entidad_b.rect.left)
    overlap_y = min(entidad_a.rect.bottom, entidad_b.rect.bottom) - max(entidad_a.rect.top, entidad_b.rect.top)
    
    # se corrige el eje donde la posicion es menor
    if overlap_x < overlap_y:
        empuje = overlap_x / 2
        if entidad_a.rect.centerx < entidad_b.rect.centerx:
            entidad_a.x -= empuje
            entidad_b.x += empuje
            
        else:
            entidad_a.x += empuje
            entidad_b.x -= empuje 
            
    else:
        empuje = overlap_y / 2
        if entidad_a.rect.centery < entidad_b.rect.centery:
            entidad_a.y -= empuje
            entidad_b.y += empuje
            
        else:
            entidad_a.y += empuje
            entidad_b.y -= empuje 
            
    entidad_a.rect.center = (entidad_a.x, entidad_a.y)
    entidad_b.rect.center = (entidad_b.x, entidad_b.y)

    
#con combinations, creas todas las combinaciones posibles de dos unidades y llamas separar con cada una
def colision_todos(entidades):
    for a, b in combinations(entidades, 2):
        colision_empuje(a, b)

#Distancia entre dos posiciones. Recibe dos tuplas de poscicion x,y y devuelve distancia 
def distancia_entre_puntos(a,b):
    dif_x = a[0] - b[0]
    dif_y = a[1] - b[1]
    return math.hypot(dif_x, dif_y)


#Todas las interacciones de daño almacenadas en una clase tipo instanciada 18 veces por cada tipo existente
#Cada "tipo" es en realidad un objeto/clase con su informacion de debilidad y fortaleza
ELECTRICO = Tipo('electric',['ground'],['electric','flying','steel'],['water','flying'])
NORMAL = Tipo('normal', ['ghost'], ['rock', 'steel'], [])
FUEGO = Tipo('fire', [], ['fire', 'water', 'rock', 'dragon'], ['grass', 'ice', 'bug', 'steel'])
AGUA = Tipo('water', [], ['water', 'grass', 'dragon'], ['fire', 'ground', 'rock'])
PASTO = Tipo('grass', [], ['fire', 'grass', 'poison', 'flying', 'bug', 'dragon', 'steel'], ['water', 'ground', 'rock'])
HIELO = Tipo('ice', [], ['fire', 'water', 'ice', 'steel'], ['grass', 'ground', 'flying', 'dragon'])
LUCHA = Tipo('fighting', ['ghost'], ['poison', 'flying', 'psychic', 'bug', 'fairy'], ['normal', 'ice', 'rock', 'dark', 'steel'])
VENENO = Tipo('poison', ['steel'], ['poison', 'ground', 'rock', 'ghost'], ['grass', 'fairy'])
TIERRA = Tipo('ground', ['flying'], ['grass', 'bug'], ['fire', 'electric', 'poison', 'rock', 'steel'])
VOLADOR = Tipo('flying', [], ['electric', 'rock', 'steel'], ['grass', 'fighting', 'bug'])
PSIQUICO = Tipo('psychic', ['dark'], ['psychic', 'steel'], ['fighting', 'poison'])
BICHO = Tipo('bug', [], ['fire', 'fighting', 'poison', 'flying', 'ghost', 'steel', 'fairy'], ['grass', 'psychic', 'dark'])
ROCA = Tipo('rock', [], ['fighting', 'ground', 'steel'], ['fire', 'ice', 'flying', 'bug'])
FANTASMA = Tipo('ghost', ['normal'], ['dark'], ['psychic', 'ghost'])
DRAGON = Tipo('dragon', ['fairy'], ['steel'], ['dragon'])
OSCURIDAD = Tipo('dark', [], ['fighting', 'dark', 'fairy'], ['psychic', 'ghost'])
ACERO = Tipo('steel', [], ['fire', 'water', 'electric', 'steel'], ['ice', 'rock', 'fairy'])
HADA = Tipo('fairy', [], ['fire', 'poison', 'steel'], ['fighting', 'dragon', 'dark'])

TODOS_LOS_TIPOS = [ELECTRICO,NORMAL,FUEGO,AGUA,PASTO,HIELO,LUCHA,VENENO,TIERRA,VOLADOR,PSIQUICO,BICHO,ROCA,FANTASMA,DRAGON,OSCURIDAD,ACERO,HADA]
TODOS_LOS_NOMBRES = {t.nombre: t for t in TODOS_LOS_TIPOS}  #Diccionario con exrecion generadora

#Recibe varios parametros y retorna el calculo de danio a aplicar a la vida. Recibe referencia de las entidades
def calculo_danio(emisor,destinatario,movimiento):          
    mult_tipo = 1  

    
    #Los pokemones pueden tener mas de un tipo (maximo 2) en ese caso se multiplican entre si
    for poke_tipo in movimiento.tipo:
        if isinstance(poke_tipo,str):   #Forzado absoluto si quedo algun tipo como string suelto que no se pueda recorrer
            poke_tipo = TODOS_LOS_NOMBRES[poke_tipo]
        for target_tipo in destinatario.tipo:
            if isinstance(target_tipo,str):
                target_tipo = TODOS_LOS_NOMBRES[target_tipo]
            mult_tipo *= poke_tipo.calcularEfectividad(target_tipo)

    cuenta = movimiento.ataque_base*(emisor.ataque/destinatario.defensa)*mult_tipo*random.uniform(0.95,1.05)
    return round(cuenta)

# def calculo_danio_enemigo(emisor,destinatario,movimiento):          
#     mult_tipo = 1  
    
#     #Los pokemones pueden tener mas de un tipo (maximo 2) en ese caso se multiplican entre si
#     for poke_tipo in movimiento.tipo:
#         mult_tipo *= poke_tipo.calcularEfectividad(destinatario.tipo)

#     cuenta = movimiento.ataque_base*(emisor.ataque/destinatario.defensa)*mult_tipo*random.uniform(0.95,1.05)
#     return cuenta



