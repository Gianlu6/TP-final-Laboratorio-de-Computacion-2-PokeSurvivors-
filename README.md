# PokeSurvivors

Trabajo final de **Laboratorio de Computación II (UNSAM)**.

Juego *survivor* hecho con **pygame**: controlás a Pikachu en un mapa infinito mientras oleadas de pokémon lo persiguen. Pikachu ataca solo con sus movimientos, sube de nivel con la experiencia de cada enemigo derrotado y junta los ítems que sueltan. Los enemigos se descargan en tiempo real de la **PokeAPI** desde un hilo secundario, con sus stats, tipos y sprites reales.

---

## Cómo correrlo

**Requisitos**
- Python 3.9 o superior (probado con 3.11.9)
- `pygame` (probado con 2.6.1)
- `requests` (probado con 2.34.2)

```bash
pip install pygame requests
```

**Ejecutar** (desde la carpeta raíz del repo, porque las rutas a `recursos/` y `sprites/` son relativas):

```bash
python PokeSurv.py
```

**Sin internet:** el juego funciona igual. Arranca con 5 pokémon guardados en local (`recursos/`). Si hay conexión, cada minuto llega una oleada nueva de 5 pokémon al azar de la primera generación. Si la API no responde, los errores se informan por consola y el juego sigue.

## Controles

| Tecla | Acción |
|---|---|
| Flechas | Mover a Pikachu |
| Espacio | Pausar / reanudar |
| Click en los botones | Start / Quit en el menú y en la pausa |
| Cualquier tecla | Volver al menú desde el Game Over |

## Mecánicas

- **Ataques automáticos** (`Ataque.py`): `ElectroTela` (área que drena vida), `Rayo` (impacta enemigos al azar), `Chispitas` (proyectiles), `Placaje` (daño por contacto, tipo normal) y `ColaFerrea` (ataque no eléctrico para enemigos tipo tierra).
- **Tabla de tipos**: los 18 tipos con inmunidades, debilidades y resistencias. El daño se calcula según el tipo del movimiento y del objetivo (`calculo_danio` en `constantes.py`).
- **Niveles y XP**: al subir de nivel mejoran las stats y las armas. Cada 5 niveles los enemigos se vuelven más fuertes y aparecen más seguido, con un tope.
- **Ítems**: al morir, un enemigo tiene un 25% de chance de soltar una **Baya** (cura), un **Caramelo Raro** (XP) o una **Moneda** (puntos).
- **Mapa infinito**: los árboles se generan por *chunks* con una semilla fija, así cada zona siempre se ve igual.
- **Game Over**: al morir se muestran kills, puntos, nivel, ítems recogidos y tiempo sobrevivido.

---

## Dónde está cada tema de la consigna

| Tema | Dónde |
|---|---|
| **Herencia y clases abstractas** | `Clases_Abs.py`: `Entidad(Sprite, ABC)` → `SerVivo` → `Personaje` / `Enemigo`; `Entidad` → `Movimiento` → `ElectroTela`, `Rayo`, `Chispitas`, `Placaje`, `ColaFerrea`; `Items.py`: `Entidad` → `Item` → `Baya`, `CarameloRaro`, `Moneda` |
| **Métodos abstractos** | `SerVivo.atacar`, `Movimiento.atacar`, `Item.aplicar_efecto` (`@abstractmethod`) |
| **Polimorfismo** | `Personaje.atacar` recorre su inventario y llama `atacar` en cada movimiento; `Item.intentar_recoger` llama `aplicar_efecto` sin saber qué ítem es |
| **Encapsulamiento** | `SerVivo` (`Clases_Abs.py`): atributos privados `__vida`, `__ataque`, `__defensa`, etc. con `@property` y setters que validan; `Tipo` (`constantes.py`) de solo lectura |
| **Atributos de clase, `@classmethod` y `@staticmethod`** | `Items.py`: `Item.recolectados`, `Item.reiniciar_contador()`, `Item.crear_sprite()`, `Item.cargar_sprite()` |
| **Decorador propio (paramétrico)** | `Items.py`: `con_probabilidad(prob)` con `functools.wraps`, aplicado a `soltar_item` |
| **Generador** | `Llamada_Api.py`: `sortear_ids(cantidad)` hace `yield` de cada id que se pide a la API |
| **Comprensiones** | `Llamada_Api.py` (tipos de la API), `PokeSurv.py` (filtrado de enemigos e ítems vivos), `constantes.py` (diccionario `TODOS_LOS_NOMBRES`) |
| **Excepción propia** | `Llamada_Api.py`: `PokeAPIError`, lanzada si la API responde con un código distinto de 200 |
| **Manejo de excepciones** | `Llamada_Api.py`: `except` específicos para `Timeout`, `ConnectionError`, `HTTPError` y `PokeAPIError`; `Items.py`: `FileNotFoundError` si falta el sprite de un ítem; `PokeSurv.py`: `queue.Empty` |
| **Concurrencia (productor-consumidor)** | `Llamada_Api.py`: `hilo_oleada` (productor) descarga pokémon y los pone en una `queue.Queue`; `PokeSurv.py`: el bucle principal (consumidor) los saca con `get_nowait()`. El hilo es `daemon` y se corta con un `threading.Event`, uno nuevo por partida |
| **Librerías investigadas** | `pygame` (sprites, grupos, cámara, máscaras de colisión, sonido) y `requests` contra la [PokeAPI](https://pokeapi.co/) con `timeout` y cache de resultados |

### Detalle del hilo de oleadas

- `convert_alpha()` de pygame **no es thread-safe**: el hilo secundario solo descarga y carga la imagen, y el hilo principal la convierte y la escala al recibirla.
- `Cache_pokemons` evita volver a pedir a la API un pokémon que ya se descargó.
- La espera de 1 minuto entre oleadas es `evento.wait(timeout=60)`: si el evento se activa (al morir o cerrar el juego), el hilo se despierta y termina en el momento, sin esperar el minuto completo.

---

## Estructura del proyecto

| Archivo | Contenido |
|---|---|
| `PokeSurv.py` | Punto de entrada: menú, bucle principal, pausa, Game Over |
| `Clases_Abs.py` | Clases base abstractas: `Entidad`, `SerVivo`, `Movimiento` |
| `Personaje.py` | Pikachu: inventario de ataques, XP y niveles |
| `Enemigo.py` | Enemigos, spawn alrededor del jugador y dificultad |
| `Ataque.py` | Movimientos y proyectiles |
| `Items.py` | Ítems, decorador `con_probabilidad` |
| `Llamada_Api.py` | Consumo de la PokeAPI, hilo de oleadas, excepción propia |
| `Mundo.py` | Árboles por chunks y `GrupoCamara` (cámara que sigue al jugador) |
| `constantes.py` | Configuración, colores, fuentes, tabla de tipos, colisiones y cálculo de daño |
| `BarraVida.py`, `Boton.py`, `sprites.py` | HUD, botones, carga de sprites y sonidos |

---

## Integrantes

| Integrante | Aportes principales |
|---|---|
| _completar_ | _completar_ |
| _completar_ | _completar_ |
| _completar_ | _completar_ |
| _completar_ | Ítems (clase abstracta, decorador `con_probabilidad`), generador `sortear_ids`, excepción `PokeAPIError` y cache, Game Over, corrección de hilos acumulados y de la dificultad entre partidas |
