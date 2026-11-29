import math
import pygame
from sprites import *
from Clases_Abs import *
from constantes import *


# ---------- PROYECTILES ----------
class Proyectiles(Entidad):
    def __init__(self, x, y, sprite, grupo,objetivo,velocidad):
        super().__init__(x, y, sprite, grupo)
        #Calculo del angulo apuntando al enemigo y cuanto tiene que moverse (SOH - CAH - TOA)
        self.velocidad = velocidad
        self.angulo = math.atan2(objetivo.y - y, objetivo.x - x)
        self.vx = math.cos(self.angulo) * self.velocidad
        self.vy = math.sin(self.angulo) * self.velocidad

        #Ajustar rotacion del sprite
        self.image = pygame.transform.rotate(self.image, -math.degrees(self.angulo)) #El ************ de pygame quiere los grados en grados y el angulo se calculo en radianes pipipi
        self.rect = self.image.get_rect(center=(x, y))

    def moverse (self): #Recibe parámetros de cuanto hay que moverse
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (self.x, self.y)

class Latigazo(Entidad):
    def __init__(self, x, y, sprite, grupo):
        super().__init__(x, y, sprite, grupo)
        self.rect = self.image.get_rect(center=(x, y))
    
    def rotar(self,axis):
        self.image = pygame.transform.flip(self.image, axis, False)
        self.rect = self.image.get_rect(center=(self.x, self.y))
                    


#--------------------------------------Ataques---------------------------------------------
class Chispitas (Movimiento):
    def __init__(self, x, y, sprite, grupo, ataque_base, tiempo_recarga, rango, tipo, velocidad):
        super().__init__(x, y, sprite, grupo, ataque_base, tiempo_recarga, rango, tipo)
        self.velocidad = velocidad*5
        self.proyectiles = []
        self.tiempo_disparo = 0
        self.ataque_base *= 0.4     #Balance de arma para que no tome lineal el ataque del personaje
        self.sprite_original = self.image
        self.image = pygame.Surface((0,0)) #Dejamos el sprite Vacio
        
    #Pasado el tiempo de recarga, crea el proyectil 
    #Este proyectil tiene asignado un enemigo target: el que este mas cerca en el momento de la creacion
    #Durante el ciclo de atacar constante, fuera del tiempo de recarga o en el .update los proyectiles se moveran hacia su target
    #Los proyectiles mueren pasado un rango (rango, pj*1000)
    #Los proyectiles se mueves y si colicionan con un enemigo de la lista quitan vida y mueren
    def atacar(self, autor, objetivos):
        if len(objetivos)!=0:
            if pygame.time.get_ticks() - self.tiempo_disparo >= self.tiempo_recarga: #Creacion de proyectiles segun tiempo recarga
                dist_mas_cercana = self.rango
                victima = None
                for enemigo in objetivos:
                    if distancia_entre_puntos(autor.posicion(),enemigo.posicion()) < dist_mas_cercana:    #Calculo del enemigo mas cercano
                        dist_mas_cercana = distancia_entre_puntos(autor.posicion(),enemigo.posicion())
                        victima = enemigo
                #Disparo a enemigo
                if victima is not None:
                    self.proyectiles.append(Proyectiles(autor.x, autor.y,self.sprite_original,autor.grupo,victima,self.velocidad))
                    sonido_chispitas.play()
                    self.tiempo_disparo = pygame.time.get_ticks()
       
        #Movimiento constante de proyectiles
            if len(self.proyectiles)!=0:    
                for proyectil in self.proyectiles:
                    proyectil.moverse()
                    #Deteccion de colicion o limite de rango
                    if distancia_entre_puntos(proyectil.posicion(),autor.posicion()) > self.rango:  #Los proyectiles mueren pasado su rango
                        proyectil.estoy_vivo = False
                        proyectil.kill()        #Kill las saca del sprite group para que no se renderice mas
                        continue

                    for enemigo in objetivos:
                        if proyectil.estoy_vivo and proyectil.rect.colliderect(enemigo.rect):
                            enemigo.quitar_vida(calculo_danio(autor,enemigo,self))
                            proyectil.estoy_vivo = False
                            proyectil.kill()
    def update(self):
        self.proyectiles[:] = [p for p in self.proyectiles if p.estoy_vivo]     
        #En la actualizacion borro los proyectiles que murieron de la lista de proyectiles activos
        #NOTA: Uso de slicing por la mutabilidad de la lista (asignar normalmente no reeplaza datos sino que apunta a misma direccion de memoria)

class Rayo (Movimiento):             #Impacto de rayos a enemigos random
    def __init__(self, x, y, sprite, grupo, ataque_base, tiempo_recarga, rango, tipo):
        super().__init__(x, y, sprite, grupo, ataque_base, tiempo_recarga, rango, tipo)
        self.ataque_base*=0.2 
        self.ultimo_ataque = 0
        self.image = pygame.Surface((0,0)) #Dejamos el sprite Vacio
        self.rayo_image = sprite
        self.rango = 600        #Alcance de 700 pixeles o casi toda la pantalla (excluye afuera de ella)
        self.timepo_rayo = 0
        self.z = 2

    def atacar(self, autor, objetivos):
        self.t_ahora = pygame.time.get_ticks()
        victimas_en_rango = []             
        if self.t_ahora - self.ultimo_ataque >= self.tiempo_recarga and len(objetivos)!=0:
            for enemigo in objetivos:                           
                if distancia_entre_puntos((autor.x,autor.y),(enemigo.x,enemigo.y))<self.rango:
                    victimas_en_rango.append(enemigo)             #Lista intermedia de enemigos que cumplen con un rango o se ven en pantalla

            if len(victimas_en_rango)!=0:
                victima = random.choice(victimas_en_rango)
                victima.quitar_vida(calculo_danio(autor,victima,self))  #Dañar enemigo aleatorio
                self.mostrar_rayo(autor.buscar_pos(victima))
                self.ultimo_ataque = self.t_ahora
                self.timepo_rayo = self.t_ahora

    def bajar_tiempo_recarga(self,valor,invulnerabilidad):
        if self.tiempo_recarga-valor>invulnerabilidad: #->Invulnerabilidad fija en todo SerVivo  
            self.tiempo_recarga-=valor

    def mostrar_rayo(self,pos):
        self.image = self.rayo_image           #Mostrar sprite de rayo
        self.rect = self.image.get_rect(midbottom=pos)

    def borrar_rayo (self):
        self.image = pygame.Surface((0,0)) #Dejamos el sprite Vacio
        self.rect = self.image.get_rect(center=(self.x,self.y))

    def update(self):
        if self.t_ahora - self.timepo_rayo >= 100:
            self.borrar_rayo()
            
class Placaje (Movimiento):     #Daño de contacto de personaje del tipo 'normal' para los que son inmunes al rayo
    def __init__(self, x, y, sprite, grupo, ataque_base, tiempo_recarga, rango, tipo):
        super().__init__(x, y, sprite, grupo, ataque_base, tiempo_recarga, rango, tipo)
        self.ataque_base = ataque_base*0.5  #Balance de arma para que no tome lineal el ataque del personaje

    def atacar(self, autor, objetivos):
        super().atacar(autor, objetivos)       
        for enemigo in objetivos:           
            if autor.rect.colliderect(enemigo.rect):
                        enemigo.quitar_vida(round(calculo_danio(autor,enemigo,self),2))

class ElectroTela (Movimiento):     #Area electrica que drena vida cada medio segundo. 
    def __init__(self, x, y, sprite, grupo, ataque_base, tiempo_recarga,rango, tipo):
        super().__init__(x, y, sprite, grupo, ataque_base, tiempo_recarga,rango, tipo)
        self.image = pygame.transform.scale_by(self.image,self.rango)
        self.rect = self.image.get_rect(center=(x, y))
        self.radio_inicial = self.rect.width // 2.5
        self.radius = self.radio_inicial      #Creacion de colicion circular
        self.ataque_base = ataque_base*0.3              #Balance de arma para que no tome lineal el ataque del personaje
        self.ultimo_ataque = 0
    
    def atacar(self,autor,objetivos):
        self.t_ahora = pygame.time.get_ticks()
        if self.t_ahora - self.ultimo_ataque > self.tiempo_recarga:
            for enemigo in objetivos:
                if pygame.sprite.collide_circle(self, enemigo):
                    enemigo.quitar_vida(calculo_danio(autor,enemigo,self))
            self.ultimo_ataque = self.t_ahora

    def subir_rango(self,nuevo_rango):
        self.rango+=nuevo_rango
        self.image = pygame.transform.smoothscale(self.image, (200*self.rango, 200*self.rango))
        self.rect = self.image.get_rect(center=(self.x,self.y))
        self.radius = self.radio_inicial*self.rango


class ColaFerrea (Movimiento):
    def __init__(self, x, y, sprite, grupo, ataque_base, tiempo_recarga, rango, tipo):
        super().__init__(x, y, sprite, grupo, ataque_base, tiempo_recarga, rango, tipo)
        self.ataque_base*=0.8
        self.image = pygame.Surface((0,0)) #Dejamos el sprite Vacio
        self.latigazo_image = sprite

        self.tiempo_latigazo = 100
        self.ultimo_ataque = 0
        self.latigazo = None
        self.direccion_atq = True

    def atacar(self, autor, objetivos):
        t_ahora = pygame.time.get_ticks()

        if t_ahora - self.ultimo_ataque >= self.tiempo_recarga:
            offset_x = -100 if autor.is_derecha else 100
            self.direccion_atq = autor.is_derecha
            self.latigazo = Latigazo(autor.x + offset_x, autor.y, self.latigazo_image, self.grupo)  #Desplazar/offset para que no este en el centro siguiendo a protagonista 
            self.latigazo.rotar(autor.is_derecha)
            self.ultimo_ataque = pygame.time.get_ticks()
        
        if self.latigazo is not None:    
            if t_ahora-self.ultimo_ataque >= self.tiempo_latigazo:
                self.latigazo.kill()
                self.latigazo = None
            else:
                offset_x = -100 if self.direccion_atq else 100
                self.latigazo.rect.center = (autor.rect.centerx + offset_x, autor.rect.centery)
                for enemigo in objetivos:
                    if self.latigazo.rect.colliderect(enemigo.rect):
                            enemigo.quitar_vida(calculo_danio(autor,enemigo,self))

# Pasado el tiempo de recarga se crea una clase Latigo con su propio sprite y colicion
# Si hay una clase Latigo instanciada se evalua cuanto tiempo se muestra animado en pantalla
# Si paso el tiempo de animacion el Latigo muere sino se evalua si un enemigo toca el Latigo para aplicarle daño


    def bajar_tiempo_recarga(self,valor,invulnerabilidad):
        if self.tiempo_recarga-valor>invulnerabilidad and self.tiempo_recarga-valor > self.tiempo_latigazo: #->Invulnerabilidad fija en todo SerVivo  
            self.tiempo_recarga-=valor

    
    def subir_rango(self,nuevo_rango):
        self.rango+=int(nuevo_rango*self.rango)
        self.latigazo_image = pygame.transform.scale(self.latigazo_image, (self.rango, self.rango))


            