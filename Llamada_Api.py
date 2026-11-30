import requests
import io
import random
import pygame

from constantes import *

#Los datos de pokemon descargados en la API se guardan en un diccionario para ahorrar tiempo de carga cuando toca de nuevo el pokemon o se reinicia la partida
Cache_pokemons = {} 

class PokeAPIError(Exception): #Excepcion propia: la lanzo cuando la API responde pero con un codigo distinto de 200
    pass

#Funcion que obtiene los datos de la API
def obtener_pokemon(id):
    id_sorteo = id
    if id_sorteo in Cache_pokemons:     #Si el pokemon que toca ya toco antes se llama al cache para retornar rapido el diccionario
        return Cache_pokemons[id_sorteo]
    try:
        req = requests.get(f"https://pokeapi.co/api/v2/pokemon/{id_sorteo}", timeout=5)
        if req.status_code != 200:
            raise PokeAPIError(f"Error en la respuesta de la API para el id {id_sorteo}: {req.status_code}")
        dicc = req.json()

        #Extraccion de tipos de la API (tiene muchas vueltas y puede ser maximo 2 tipos el pokemon)
        tipo_api = []
        for pos in dicc['types']:
            tipo_api.append(pos['type']['name'])   

        #Comprenhencion que compara la lista de strings de la api y le asigna una clase "tipo" segun su atributo tipo.nombre
        #Los tipos son listas de clases porque su contenido tiene toda la informacion de comportamiento, debilidades y fortalezas en ataque 
        tipos = [t for t in TODOS_LOS_TIPOS if t.nombre in tipo_api]

        #Recopilacion de datos finales
        poke_dato = {'nombre':dicc['name'],'ataque':dicc['stats'][1]['base_stat'],'defensa':dicc['stats'][2]['base_stat'],
                     'vida':dicc['stats'][0]['base_stat'],'velocidad':dicc['stats'][5]['base_stat'],'tipo':tipos,
                     'altura':dicc['height'], 'sprite_url':dicc['sprites']['front_default']}

        #Extraer imagen sprite de la URL y cargarla en memoria
        img_req = requests.get(poke_dato['sprite_url'], timeout=5)
        img_req.raise_for_status()
        imagen_byte = io.BytesIO(img_req.content)

        poke_imagen = pygame.image.load(imagen_byte)

        poke_dato['sprite'] = poke_imagen
        #Como el metodo .convert_alpha() NO es thread safe entonces se aplicara mas adelante
        #NOTA: Pygame gráfico en general NO es thread safe

        Cache_pokemons[id_sorteo] = poke_dato # Lo agrego para que la proxima vez que toque el mismo pokemon no haga otra llamada a la API

        return poke_dato
    
    except requests.exceptions.Timeout as e:
        print(f"Timeout al obtener datos del pokemon con id {id_sorteo}: {e}")
        return None
    except requests.exceptions.ConnectionError as e:
        print(f"Error de conexion al obtener datos del pokemon con id {id_sorteo}: {e}")
        return None
    except requests.exceptions.HTTPError as e:
        print(f"Error HTTP al obtener datos del pokemon con id {id_sorteo}: {e}")
        return None
    except PokeAPIError as e:
        print(f"Error de API para el id {id_sorteo}: {e}")
        return None
    except Exception as e:
        print(f"Error inesperado al obtener datos del pokemon con id {id_sorteo}: {e}")
        return None


def sortear_ids(cantidad):
    for i in range(cantidad):
        yield random.randint(1,151)  #Sorteo de IDs de pokemon entre 1 y 151


#Funcion target del hilo. Administra las llamadas con una queue
def hilo_oleada(cola_datos, evento_terminacion):
    while not evento_terminacion.is_set():  #Mientras no se dispare el evento de terminacion de hilos
        
        if evento_terminacion.is_set():     #Vuelve a preguntar si el juego termino por si en la pausa lo quitaste
            return
            
        ids_tanda = sortear_ids(5) # Sorteo de 5 IDs
        nueva_tanda = []

        for p in ids_tanda:
            if evento_terminacion.is_set(): #Mientras no se dispare el evento de terminacion de hilos
                return
            datos = obtener_pokemon(p)  #Llamo a la funcion que trae datos de la API
            if datos:   #Si datos no esta vacio, mete el resultado en la lista
                nueva_tanda.append(datos)

        if nueva_tanda:     #Si hay algo en la lista nueva_tanda
            cola_datos.put(nueva_tanda)


        if evento_terminacion.wait(timeout=60):  #Este seria el "delay de 1 minuto" por oleada
            return
        # El .wait() duerme el proceso durante 60 segundos a menos que el evento_terminacion sea disparado
        # En ese caso retorna automaticamente para cerrar el hilo

#El hilo secuntario cuyo target es esta funcion, deposita en la cola 5 datos de pokemon y se duerme cada 1 minuto
