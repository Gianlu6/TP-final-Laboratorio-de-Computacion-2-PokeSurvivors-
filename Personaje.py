from Ataque import *
from Clases_Abs import SerVivo
from Enemigo import *
from sprites import *

class Personaje(SerVivo):
    def __init__(self, vida_max, ataque, defensa, tipos, x, y, image, grupo, rango,velocidad):
        super().__init__(vida_max, ataque, defensa, tipos, x, y, image, grupo,velocidad)
        self.vida = vida_max        #Esto fue privatizado y convertido con @property en la clase SerVivo
        self.rango = rango
        self.grupo = grupo

        #Guardo el sprite normal e invertido horizontalmente para la direccion de mirada
        self.image_original = self.image
        self.image_invertida = pygame.transform.flip(self.image_original, True, False)
        self.is_derecha = False

        #Atributos de nivel
        self.nivel = 1
        self.xp = 0
        self.xp_max = 100
        self.puntos = 0

        #Ajuste de la hitbox
        self.rect = self.rect.inflate(-55, -55)
        self.rect.center = (x,y)

        #Instancia de los ataques
        self.inventario = [ElectroTela(self.x, self.y, electroTela_sprite, grupo, self.ataque,500,self.rango,ELECTRICO),
                            Placaje(self.x, self.y, pygame.Surface((0,0)), grupo, self.ataque,500,0,NORMAL),
                            Rayo(x,y,rayoATQ_sprite,grupo,self.ataque,800,1,ELECTRICO), 
                            Chispitas(self.x, self.y,rayito_sprite,self.grupo,self.ataque,500,400,ELECTRICO,self.velocidad),
                            ColaFerrea(self.x, self.y, colaferrea_sprite, self.grupo, self.ataque, 1000, 100, ACERO)]



    #Cuando personaje ataca itera los ataques que tiene y llama el metodo atacar
    def atacar(self):
        for movimiento in self.inventario:
            movimiento.atacar(self, enemigos)

    def actualizar_posicion_armas(self):    #Refresca pocicion de ataques que siguen a personaje y se desfasan por separacion
        for movimiento in self.inventario:
            if type(movimiento) is ElectroTela or type(movimiento) is ColaFerrea:
                dx = (self.x + movimiento.offset_x) - movimiento.x
                dy = (self.y + movimiento.offset_y) - movimiento.y
                movimiento.moverse(dx, dy)

    def ganar_xp(self, cantidad):
        self.xp += cantidad
        if self.xp >= self.xp_max:
            self.subir_nivel()     

    def subir_nivel(self):
        self.xp -= self.xp_max
        self.nivel += 1
        sonido_nivel.play()
        self.vida_max += random.randint(10,20)      #Incremento random aaa
        self.curar_vida(20)
        self.ataque += random.randint(3,5)
        self.defensa += random.randint(5,10)
        self.xp_max = int(self.xp_max * 1.3)        #Cada nivel alcanzado cuesta un 30% mas que el anterior

        for movimiento in self.inventario:
            movimiento.ataque_base *= 1.2           #El ataque del arma sube un 20% del ataque base del personaje
            if hasattr(movimiento, "subir_rango"):      #Algunas armas suben su rango y el tamaño de su colicion e imagen
                movimiento.subir_rango(0.05)
            if hasattr(movimiento, "bajar_tiempo_recarga"):      #El rayo baja su cooldown
                movimiento.bajar_tiempo_recarga(50, self.invulnerabilidad)

        #Aumento de dificultad de enemigos cada 5 niveles
        if self.nivel % 5 == 0:
            aumento_De_dificultad()

    #Por temas de prioridad y orden cronologico de dibujado uso del update para forzar la modificacion de la direccion de la imagen
    def update(self):
        if pygame.time.get_ticks() - self.tiempo_danio >= self.invulnerabilidad:
            self.image = self.image_original
            self.tiempo_danio = 0
            if self.is_derecha:
                self.image = self.image_original
            else:
                self.image = self.image_invertida
    
    def mostrar_numeros_impacto(self, superficie, offset):
        barra_ancho = 50
        barra_alto = 6

        barra_x = self.rect.centerx - (barra_ancho // 2) - offset.x
        barra_y = self.rect.top - 25 - offset.y

        ratio = self.xp / self.xp_max
        ancho_actual = int(barra_ancho * ratio)

        bg_barra = pygame.Rect(barra_x, barra_y, barra_ancho, barra_alto)
        xp_barra = pygame.Rect(barra_x, barra_y, ancho_actual, barra_alto)

        pygame.draw.rect(superficie, NEGRO, bg_barra)
        pygame.draw.rect(superficie, AMARILLO, xp_barra)
        mostrar_texto(f"Nv.{self.nivel}", FUENTE_DANIO, BLANCO, barra_x, barra_y - 20)