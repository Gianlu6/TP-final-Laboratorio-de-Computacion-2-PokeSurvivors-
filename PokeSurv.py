import pygame       #Se instala con pip install pygame
import sys          #Para cerrar la ejecucion de codigo si se cierra el juego
import threading
import queue

from constantes import *                           #Librerías propias
from Personaje import Personaje
from Enemigo import *
from Mundo import *        #Importarlo de esta manera evita un error de 'Modulo'
from Ataque import *
from BarraVida import *
from sprites import *
from Boton import *
from Llamada_Api import *
from Items import Item, soltar_item     #Importo solo lo que uso de Items

#variables de juego
juego_pausado = False
contador_muertes = 0
items = []          #Lista con los items que estan tirados en el mapa

#cargar imagen de menu
menu_start = pygame.image.load("sprites/menu_start.png").convert_alpha()
menu_quit = pygame.image.load("sprites/menu_quit.png").convert_alpha()

#crear botones
boton_start = Boton(425, 260, menu_start, 5)
boton_quit = Boton(425, 360, menu_quit, 5)

arbol_img = cargar_imagen_arbol("recursos/Oak_Tree.png")

#Creacion de variables para usar hilos
cola_main = queue.Queue()                   #Cola donde se dejan los datos de la API y el bucle principal los extrae
evento_terminador = threading.Event()       #Evento para finalizar el hilo daemon

#Spawn de 5 por defecto para que no este vacio al principio (Criterio de eleccion: los mas debiles y con ventaja para Pikachu)
spawn_inicial = [{'nombre': 'magikarp', 'ataque': 10, 'defensa': 55, 'vida': 20, 'velocidad': 80, 'tipo': ['water'], 'altura': 9, 'sprite_url': 'recursos/magikarp.png'}, 
                {'nombre': 'horsea', 'ataque': 40, 'defensa': 70, 'vida': 30, 'velocidad': 60, 'tipo': ['water'], 'altura': 4, 'sprite_url': 'recursos/horsea.png'}, 
                {'nombre': 'tentacool', 'ataque': 40, 'defensa': 35, 'vida': 40, 'velocidad': 70, 'tipo': ['water', 'poison'], 'altura': 9, 'sprite_url': 'recursos/tentacool.png'}, 
                {'nombre': 'pidgey', 'ataque': 45, 'defensa': 40, 'vida': 40, 'velocidad': 56, 'tipo': ['normal', 'flying'], 'altura': 3, 'sprite_url': 'recursos/pidgey.png'}, 
                {'nombre': 'zubat', 'ataque': 45, 'defensa': 35, 'vida': 40, 'velocidad': 55, 'tipo': ['poison', 'flying'], 'altura': 8, 'sprite_url': 'recursos/zubat.png'}]
spawn_activo = []


def menu_principal():
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if boton_start.rect.collidepoint(event.pos):
                    return
                elif boton_quit.rect.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

        camara_grupo.dibujar_fondo()
        boton_start.dibujar(VENTANA)            # solo dibuja
        boton_quit.dibujar(VENTANA)
        pygame.display.flip()
        RELOJ.tick(60)

#Pantalla que aparece al morir, muestra el resumen de la partida hasta que toques una tecla
def pantalla_game_over(resumen):
    fondo = VENTANA.copy()                                      #Congelo el ultimo frame del juego
    capa_oscura = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    capa_oscura.fill((0, 0, 0, 160))                            #Negro semitransparente (el 4to valor es el alfa)

    minutos, segundos = divmod(resumen["tiempo_ms"] // 1000, 60)
    lineas = [f"Kills: {resumen['kills']}",
              f"Puntos: {resumen['puntos']}",
              f"Nivel: {resumen['nivel']}",
              f"Items: {resumen['items']}",
              f"Tiempo: {minutos:02}:{segundos:02}"]

    inicio = pygame.time.get_ticks()        #Ignoro teclas el primer segundo para no saltear la pantalla sin querer

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if pygame.time.get_ticks() - inicio > 1000:
                if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    return                  #Vuelvo a main() y de ahi al menu

        VENTANA.blit(fondo, (0, 0))
        VENTANA.blit(capa_oscura, (0, 0))

        titulo = "GAME OVER"
        mostrar_texto(titulo, FUENTE_POKEMON2, AMARILLO, WIDTH//2 - FUENTE_POKEMON2.size(titulo)[0]//2, 180)

        for i, linea in enumerate(lineas):  #Cada linea 50 pixeles mas abajo que la anterior
            mostrar_texto(linea, FUENTE_POKEMON2, BLANCO, WIDTH//2 - FUENTE_POKEMON2.size(linea)[0]//2, 280 + i*50)

        aviso = "Toca una tecla para volver al menu"
        mostrar_texto(aviso, FUENTE_DANIO, BLANCO, WIDTH//2 - FUENTE_DANIO.size(aviso)[0]//2, 560)

        pygame.display.flip()
        RELOJ.tick(60)

def nueva_partida():
    global camara_grupo, prota, barra_prota, juego_pausado, contador_muertes

    juego_pausado = False
    reiniciar_arboles()
    contador_muertes = 0
    enemigos.clear()
    reiniciar_dificultad()
    items.clear()               #Vacio los items de la partida anterior. Con clear no hace falta global porque modifico la lista, no la reasigno
    Item.reiniciar_contador()
    camara_grupo = GrupoCamara("recursos/pasto.jpg")
    prota = Personaje(1000, 55, 40, ELECTRICO, WIDTH//2, HEIGHT//2,
                      prota_sprite, camara_grupo, 1, VELOCIDAD_PERSONAJE)
    barra_prota = BarraVida(100, 600, 300, 50, prota.vida_max)
            
def jugar():
    global juego_pausado, contador_muertes, evento_terminador
    global spawn_activo

    inicio_partida = pygame.time.get_ticks()    #Guardo en que milisegundo arranco la partida
    
    #Se inician el hilo secundario
    evento_terminador = threading.Event()
    hilo1 = threading.Thread(target=hilo_oleada,args=(cola_main,evento_terminador),daemon=True)
    hilo1.start()
    ejecutando = True

    #Cargar los pokemones iniciales y sus sprites:
    spawn_activo[:] = [p.copy() for p in spawn_inicial] #COPIAR lista. NUNCA ASIGNAR DIRECTAMENTE
    for pokemon in spawn_activo:
        if "sprite_final" not in pokemon:
            img_cruda = pygame.image.load(pokemon["sprite_url"]).convert_alpha() 
            normalizar_escala = 30*((pokemon['altura']*10)**COEFICIENTE_ESCALA)      
            pokemon["sprite_final"]= pygame.transform.scale(img_cruda, (normalizar_escala, normalizar_escala))

    #BUCLE PRINCIPAL----------------------------------------------------------
    while True:
        #Si cerras ventana se procede a cerrar el juego y limpiar todo
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                ejecutando = False
                evento_terminador.set() 
                pygame.quit()
                sys.exit()


            # Espera teclas para pausar con barra espaciadora
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                juego_pausado = not juego_pausado

            if juego_pausado and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if boton_start.rect.collidepoint(event.pos):
                    juego_pausado = False
                elif boton_quit.rect.collidepoint(event.pos):
                    evento_terminador.set() 
                    pygame.quit()
                    sys.exit()

        #Espera de las teclas para moverse
        if not juego_pausado:
            tecla = pygame.key.get_pressed()
            if tecla[pygame.K_LEFT]:
                prota.moverse(-prota.velocidad, 0)
                prota.is_derecha = True
            if tecla[pygame.K_RIGHT]:
                prota.moverse(prota.velocidad, 0)
                prota.is_derecha = False
            if tecla[pygame.K_UP]:
                prota.moverse(0, -prota.velocidad)
            if tecla[pygame.K_DOWN]:
                prota.moverse(0, prota.velocidad)

            #Actualizar chunk de arboles
            actualizar_arboles(prota, camara_grupo, arbol_img)


            #Cambio de oleada
            try:                                                #A menos que la cola este vacia, constantemente esta esperando los datos
                oleada_recibida = cola_main.get_nowait()        #Parecido al comando .get() pero en vez de bloquearse cuando esta vacia lanza una exepcion (PROBAR QUE PASA CON GET SOLO)
                for pokemon in oleada_recibida:
                    if "sprite_final" not in pokemon:

                        pokemon["sprite_final"] = pokemon["sprite"].convert_alpha()   #Recien aca se recorta la imagen porque era una operacion Thread-safe 

                        #Normalizador de escalas para que la diferencia de tamaños entre pokemones no sea zarpada. 
                        # 30 (escala Prota) por la altura en cm (La api la guarda en dm) y un "exponente de comprecion" o raiz que 
                        # achique los valores grandes y agrande los chicos. Cuanto mas chico sea el valor menos diferencia de escala va a ver
                    
                        escala_normalizada = 30*((pokemon['altura']*10)**COEFICIENTE_ESCALA)      
                        pokemon["sprite_final"]= pygame.transform.scale(pokemon["sprite"], (escala_normalizada, escala_normalizada))
                spawn_activo = oleada_recibida          #Los datos depositados en oleada_recibida pasan a la lista que usa el spawn constantemente
            except queue.Empty:
                pass    #Ignorar si no hay oleada nueva

            #SPAWN DE ENEMIGOS
            if spawn_activo: #Se hay especies cargadas en el spawn_activo
                spawneo_enemigos(prota, camara_grupo,spawn_activo)
            
            arboles = arboles_cercanos(prota)

            #Ataque de enemigos al prota
            for enemigo in enemigos:
                enemigo.atacar(prota)
                for arbol in arboles:
                    colision_solida(enemigo, arbol)


            #Hacer que el prota no se solape con los arboles             
            for arbol in arboles:
                colision_solida(prota, arbol) 

            #ATAQUE DEL PERSONAJE Y EVALUACION DE KILLS ENEMIGAS:
            prota.atacar()
            for e in enemigos:
                if not e.estoy_vivo:
                    contador_muertes += 1
                    prota.puntos += PUNTOS_POR_KILL
                    prota.ganar_xp(25)
                    item_soltado = soltar_item(e.x, e.y, camara_grupo)     #El decorador decide si suelta algo o devuelve None
                    if item_soltado is not None:
                        items.append(item_soltado)
            enemigos[:] = [e for e in enemigos if e.estoy_vivo]

            #RECOLECCION DE ITEMS:
            for item in items:
                item.intentar_recoger(prota)
            items[:] = [item for item in items if item.alive()]     #Saco de la lista los que ya se agarraron (kill los saca del grupo)

            
    
            if prota.vida <= 0:
                evento_terminador.set()     # Cierro el hilo de oleadas para que no siga corriendo en segundo plano
                tiempo_ms = pygame.time.get_ticks() - inicio_partida    #Lo que dura la partida es el ahora menos el inicio
                datos_juego = {
                                "kills": contador_muertes, 
                                "puntos": prota.puntos, 
                                "nivel": prota.nivel, 
                                "items": Item.recolectados, 
                                "tiempo_ms": tiempo_ms
                                }
                return datos_juego                    # murió: vuelve a main()



        #Actualizacion de sprites y posiciones
        prota.actualizar_posicion_armas()
        camara_grupo.update()
        camara_grupo.dibujar_fondo()
        camara_grupo.camara_centrada(prota)

        #Actualizacion de barras y textos
        barra_prota.dibujar(VENTANA, prota.vida, prota.vida_max)
        mostrar_texto(f"{prota.vida}/{prota.vida_max}", FUENTE_POKEMON2, AMARILLO, 200, 610)
        mostrar_texto(f"{prota.vida}/{prota.vida_max}", FUENTE_POKEMON1, NEGRO, 200, 610)
        mostrar_texto(f"Kills: {contador_muertes}", FUENTE_POKEMON2, NEGRO, 100, 100)
        mostrar_texto(f"Puntos: {prota.puntos}", FUENTE_POKEMON2, NEGRO, 800, 100)

        #MENU PAUSA
        if juego_pausado:
            boton_start.dibujar(VENTANA)
            boton_quit.dibujar(VENTANA)

        #Refresco de pygame
        pygame.display.flip()
        RELOJ.tick(60)          #Limitacion de clock a 60 fps 

#Creación de la función principal
def main():
    while True:
        menu_principal()
        nueva_partida()
        resumen = jugar()
        pantalla_game_over(resumen)
    
if __name__ =='__main__':               #Llamada al main() para ejecutar código principal
    pygame.init()
    RELOJ = pygame.time.Clock()
    pygame.display.set_caption("Pokemon Survivor")

    pygame.mixer.music.load("recursos/Musica.mp3")        #reproductor de musica de fondo
    pygame.mixer.music.set_volume(0.15)                      
    pygame.mixer.music.play(-1)

    camara_grupo = GrupoCamara("recursos/pasto.jpg")   # para que exista en el primer menú
    main()