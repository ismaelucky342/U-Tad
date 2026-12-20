# Tema 3 · Programación concurrente: multiprocesos, threads y corrutinas

> Asignatura PAPR · Python · Módulos: `threading`, `multiprocessing`, `asyncio` (+ `aiohttp`, `aiofiles`)

---

## 1. El paradigma concurrente

### 1.1 Concepto
**Concurrencia** = capacidad de un sistema para gestionar **varias tareas en curso durante el mismo intervalo de tiempo** (también llamada, en este temario, programación asíncrona). Va desde un programa que emula paralelismo hasta un SO multiprocesador gestionando todos sus procesos. Surge por las limitaciones de la programación secuencial y la necesidad de rendimiento, escalabilidad y capacidad de respuesta (cloud, tiempo real, sistemas distribuidos).

- **Programa secuencial**: instrucciones en orden lineal.
- **Programa concurrente**: varios procesos/hilos **superpuestos** que comparten recursos y, a veces, cooperan. Dos procesos son concurrentes si sus instrucciones se **intercalan** en el tiempo.

### 1.2 Relaciones entre procesos concurrentes

| Relación | Cuándo | Ejemplo |
|---|---|---|
| **Independencia** | No comparten información ni recursos. | Renderizar cada fotograma de una película de animación (pueden estar en equipos distintos). |
| **Competencia** | Acceden a recursos comunes y deben coordinarse para evitar conflictos. | Procesos de un SO compitiendo por CPU/memoria, sin resolver un problema común. |
| **Cooperación** | Colaboran en partes distintas de un mismo problema intercambiando información. | Simulaciones meteorológicas, de fluidos o moléculas (paso de mensajes entre equipos). |

Para implementarlas hacen falta mecanismos de **sincronización** y **comunicación**.

### 1.3 Concurrencia vs. paralelismo

| | **Concurrencia** | **Paralelismo** |
|---|---|---|
| Idea | Gestionar varias tareas *en progreso* a la vez | Ejecutar varias tareas *realmente al mismo tiempo* |
| Naturaleza | Concepto de **organización/estructura** | Concepto de **ejecución** |
| Hardware | No lo requiere (puede ser 1 núcleo, tareas alternadas) | Requiere varios núcleos/CPU o sistemas distribuidos |
| Beneficio | Aprovechar esperas (mientras una espera E/S, otra usa la CPU) | Más rendimiento en cálculo intensivo |

Se puede tener concurrencia sin paralelismo (varios hilos en un núcleo) y paralelismo sin cooperación. En la práctica se combinan: un programa se **estructura** concurrentemente y se **ejecuta** en paralelo si el hardware lo permite.

### 1.4 Sincronización y comunicación
- **Sincronización**: coordinar el orden de ejecución y el acceso a recursos compartidos.
  - **Sincronización condicional**: un proceso espera hasta que se cumpla una condición.
  - **Exclusión mutua**: solo un proceso accede a un recurso compartido a la vez (evita **condiciones de carrera** e inconsistencias).
- **Comunicación**: intercambio de datos entre procesos (imprescindible en los cooperativos); exige sincronizar lecturas/escrituras y proteger los datos compartidos.

**Modelos de concurrencia**
- **Variables compartidas**: los procesos acceden a memoria común; requiere mecanismos como **semáforos, regiones críticas o monitores**.
- **Paso de mensajes**: se comunican enviando/recibiendo mensajes; puede ser **asíncrono** (el emisor no se bloquea), **síncrono** (bloqueante hasta respuesta) o por **RPC** (llamadas remotas, procesos distribuidos).

### 1.5 Estados de un proceso
Gestionados por el **planificador** del SO (según prioridades/políticas):
- **Preparado**: listo para ejecutar, pero aún sin CPU disponible.
- **En ejecución**: el procesador ejecuta activamente sus instrucciones.
- **Bloqueado**: espera un suceso externo (p. ej. una operación de E/S).

### 1.6 Arquitecturas de ejecución
- Físicamente: sistemas **monohilo** y **multihilo**.
- Lógicamente:
  - **Multiprocesamiento**: cada proceso tiene su propio procesador/hilo → **paralelismo real**.
  - **Multiprogramación**: varios procesos comparten uno o más procesadores; el sistema los interrumpe y reanuda por turnos (*time-slicing*) → **pseudoparalelismo**.

---

## 2. Threads (hilos) en Python

Un **thread** es una unidad **ligera** de ejecución dentro de un proceso. Todos los hilos de un proceso **comparten memoria** → intercambiar datos es fácil, pero hay riesgo de **condiciones de carrera**.

Operaciones básicas: `start()` (inicia el hilo) · `join()` (el hilo actual espera a que otro termine).

### 2.1 Dos formas de crear hilos
**a) Subclase de `Thread` redefiniendo `run()`**
```python
import threading, time

class MiHilo(threading.Thread):
    def __init__(self, nombre, retardo):
        super().__init__()
        self.nombre = nombre
        self.retardo = retardo

    def run(self):                       # código que ejecuta el hilo
        print(f"[{self.nombre}] Iniciando ejecución...")
        for i in range(5):
            print(f"[{self.nombre}] Iteración {i+1}")
            time.sleep(self.retardo)
        print(f"[{self.nombre}] Finalizando ejecución.\n")

hilo1 = MiHilo("Hilo-A", 1)
hilo2 = MiHilo("Hilo-B", 0.8)
hilo1.start(); hilo2.start()
hilo1.join();  hilo2.join()
print("Todos los hilos han terminado.")
```
**b) Instanciando `Thread` con una función (`target`) y `args`**
```python
def tarea(nombre, retardo):
    ...

hilo1 = threading.Thread(target=tarea, args=("Hilo-A", 1))
hilo2 = threading.Thread(target=tarea, args=("Hilo-B", 0.8))
hilo1.start(); hilo2.start()
hilo1.join();  hilo2.join()
```

### 2.2 Condición de carrera (*race condition*)
Una operación aparentemente atómica como `number += delta` son **varios pasos**: leer → sumar → escribir (en ensamblador: `MOV EAX,[number]` / `ADD EAX,[delta]` / `MOV [number],EAX`). Si hay un cambio de contexto en medio, otro hilo usa el valor antiguo y se **pierden actualizaciones**.

**Ejemplo (cuenta bancaria, sin protección)**
```python
import threading, time

class BankAccount:
    def __init__(self, balance=0):
        self.balance = balance

    def withdraw(self, amount):
        if self.balance >= amount:
            new_balance = self.balance - amount
            time.sleep(0.1)              # simula retardo
            self.balance = new_balance
        else:
            raise ValueError("Insufficient balance")

account = BankAccount(1000)
t1 = threading.Thread(target=account.withdraw, args=(500,))
t2 = threading.Thread(target=account.withdraw, args=(700,))
t1.start(); t2.start(); t1.join(); t2.join()
print(f"Final account balance: {account.balance}")
```
Ambos hilos comprueban `balance >= amount` antes de que el otro escriba → los dos retiran (1000 → 500 y 1000 → 300) y el saldo final es **incorrecto** (300 o 500 según quién escriba el último) en lugar de rechazar la segunda retirada.

### 2.3 Mecanismos de sincronización

**Semáforos** — contador + lista de procesos bloqueados.
- `wait`/`acquire`: decrementa el contador si es > 0; si no, **bloquea** el proceso.
- `signal`/`release`: incrementa el contador o desbloquea a uno en espera.
- Flexibles, pero un mal uso causa **interbloqueos (deadlock)** o **inanición**.

```python
import threading, time
from threading import Semaphore

class BankAccount:
    def __init__(self, balance=0):
        self.balance = balance
        self._sem = Semaphore(1)         # 1 permiso => exclusión mutua

    def withdraw(self, amount):
        self._sem.acquire()
        try:
            if self.balance >= amount:
                new_balance = self.balance - amount
                time.sleep(0.1)
                self.balance = new_balance
                return new_balance
            else:
                raise ValueError("Insufficient balance")
        finally:
            self._sem.release()          # siempre liberar, aunque haya excepción

def run_within_thread(account, amount):
    try:
        account.withdraw(amount)
        print(f"[{threading.current_thread().name}] Withdraw {amount} OK. Balance: {account.balance}\n")
    except Exception as e:
        print(f"[{threading.current_thread().name}] Handled error: {e}\n")

account = BankAccount(1000)
t1 = threading.Thread(target=run_within_thread, args=(account, 500), name="T1")
t2 = threading.Thread(target=run_within_thread, args=(account, 700), name="T2")
t1.start(); t2.start(); t1.join(); t2.join()
print(f"Final account balance: {account.balance}")
```

**Locks** (semáforos binarios, contador 0/1) — garantizan **exclusión mutua** sobre una **sección crítica**. Con `with` se adquiere/libera automáticamente.
```python
from threading import Lock

class BankAccount:
    def __init__(self, balance=0):
        self.balance = balance
        self._lock = Lock()

    def withdraw(self, amount):
        with self._lock:                 # sección crítica protegida
            if self.balance >= amount:
                new_balance = self.balance - amount
                time.sleep(0.1)
                self.balance = new_balance
                return new_balance
            else:
                raise ValueError("Insufficient balance")
```
(Mismo `run_within_thread` y mismo lanzamiento de hilos que en el ejemplo anterior.) Resultado: el primer hilo que entra retira su importe y el segundo recibe `Insufficient balance` (saldo final 500 si entra antes T1, 300 si entra antes T2; nunca un valor inconsistente).

### 2.4 El GIL (*Global Interpreter Lock*)
- En **CPython**, solo **un hilo** puede ejecutar código Python a la vez, incluso con varios núcleos.
- Simplifica la gestión de memoria y evita errores de concurrencia, pero **limita el rendimiento en tareas intensivas de CPU**: más hilos **no** aceleran el cálculo puro.
- Los hilos **sí** son útiles cuando se espera por eventos externos (**red, E/S**).

**Demostración** (cuenta atrás de 500 millones):
```python
def countdown(n):
    while n > 0:
        n -= 1

COUNT = 500_000_000
countdown(COUNT)                 # ~9 s (secuencial)
```
```python
import threading
t1 = threading.Thread(target=countdown, args=(COUNT // 2,))
t2 = threading.Thread(target=countdown, args=(COUNT // 2,))
t1.start(); t2.start(); t1.join(); t2.join()   # ~10 s  -> ¡no mejora, incluso empeora!
```
Con 2 hilos tarda casi lo mismo o más: el GIL impide paralelizar y se suman los **cambios de contexto**.

- **Python ≥ 3.13** permite **desactivar el GIL** (mejora de rendimiento), pero con menos estabilidad y requiere adaptar librerías que asumen su existencia.

### 2.5 `multiprocessing`: alternativa al GIL
Crea **procesos independientes**, cada uno con **su propio intérprete y memoria** → **paralelismo real** en todos los núcleos.
- **Inconveniente**: no comparten memoria → la comunicación debe hacerse con mecanismos controlados: **`Queue`, `Pipe`** o variables compartidas gestionadas por el módulo.
- Crear procesos es **más costoso** que crear hilos, pero es la solución oficial para procesamiento paralelo en Python.

```python
from multiprocessing import Process, Pipe

def proceso_a(conn):
    print("[A] Enviando mensaje a B...")
    conn.send("Hola desde el proceso A")
    respuesta = conn.recv()
    print(f"[A] Recibido de B: {respuesta}")
    conn.close()

def proceso_b(conn):
    mensaje = conn.recv()
    print(f"[B] Recibido de A: {mensaje}")
    conn.send("Saludos desde el proceso B")
    conn.close()

if __name__ == "__main__":                 # obligatorio en multiprocessing (sobre todo en Windows)
    conn_a, conn_b = Pipe()                # dos extremos conectados
    p1 = Process(target=proceso_a, args=(conn_a,))
    p2 = Process(target=proceso_b, args=(conn_b,))
    p1.start(); p2.start()
    p1.join();  p2.join()
    print("Comunicación finalizada correctamente.")
```

---

## 3. Corrutinas y `asyncio`

### 3.1 Idea y cuándo usar cada mecanismo
`asyncio` (biblioteca estándar desde Python 3.4) gestiona tareas concurrentes en **un único hilo**. Las **corrutinas** pueden **suspenderse** y ceder el control al **event loop** (bucle de eventos), que decide qué otra corrutina continúa. Aprovecha los **tiempos de espera de E/S**, evitando bloquear el programa.

| Mecanismo | Basado en | Ideal para |
|---|---|---|
| `threading` | Hilos | Pocas tareas concurrentes con E/S rápidas. |
| `multiprocessing` | Procesos | Tareas con mucha **CPU** (paralelismo real). |
| `asyncio` | Corrutinas | **Muchas tareas de E/S lentas** (HTTP, BBDD, red) sin carga de CPU intensiva. |

> `asyncio` **no acelera el procesamiento**, optimiza los **tiempos de espera**.

### 3.2 Ejemplo ilustrativo: torneo de ajedrez simultáneo
Un profesional juega contra 24 amateurs. Profesional: 5 s por jugada; amateur: 55 s; 30 turnos (60 movimientos) por partida.
- **Síncrono** (partida tras partida): (55 + 5) · 30 = 1800 s por partida → 24 partidas = **12 horas**.
- **Asíncrono** (mueve en una mesa y pasa a la siguiente mientras los amateurs piensan): una ronda por las 24 mesas = 24 · 5 = 120 s; 30 rondas = **1 hora** (≈ 8,3 % del tiempo).

### 3.3 Sintaxis básica
- `async def f(): ...` declara una **corrutina**. Dentro puede usar `await`, `return` y `yield` (con `yield` → *generador asíncrono*, útil para streams, ficheros grandes, mensajes de red).
- `await otra_corrutina()` **suspende** la actual hasta tener el resultado y **cede el control al event loop**; al terminar la operación se reanuda justo donde se quedó.
- `return` devuelve un valor, pero se obtiene mediante `await` o a través de una `Task`.
- En **Jupyter** (que ya usa asyncio internamente) hace falta habilitar bucles anidados:
  ```python
  import nest_asyncio
  nest_asyncio.apply()
  ```

```python
import asyncio

async def ejemplo():
    print("Inicio de la corrutina")
    await asyncio.sleep(1)          # espera NO bloqueante
    print("Fin de la corrutina")

asyncio.run(ejemplo())
```

### 3.4 Mecanismos principales

| Elemento | Descripción |
|---|---|
| `asyncio.run(coro())` | Punto de entrada: arranca el **event loop** y ejecuta la corrutina principal. No se puede usar si ya hay un event loop activo en el hilo. |
| `await coro()` | Suspende la ejecución actual hasta que la corrutina invocada termine. |
| `asyncio.create_task(coro())` | **Programa** la corrutina en el event loop envuelta en una `Task` (ejecución concurrente); se puede cancelar con `.cancel()`. |
| *Awaitables* | Objetos sobre los que se puede hacer `await`: corrutinas, `Task`s y `Future`s. |
| `asyncio.sleep(t)` | Suspende la corrutina `t` s **sin bloquear el hilo** (otras corrutinas avanzan). |
| `asyncio.gather(*aws)` | Ejecuta varios awaitables concurrentemente y espera a todos; devuelve los resultados **en el orden de los argumentos**. |
| `asyncio.wait_for(aw, t)` | Espera como máximo `t` s; si se supera lanza `TimeoutError`. |

### 3.5 Síncrono vs. asíncrono
```python
# ASÍNCRONO: ~1 s en total
import asyncio, time

async def count():
    print("One")
    await asyncio.sleep(1)
    print("Two")

async def main():
    await asyncio.gather(count(), count(), count())

t = time.time()
asyncio.run(main())
print(f"Tiempo de ejecución: {time.time() - t:.2f} segundos")
```
```python
# SÍNCRONO (bloqueante): ~3 s en total
import time

def count():
    print("One")
    time.sleep(1)
    print("Two")

def main():
    for _ in range(3):
        count()

t = time.time()
main()
print(f"Tiempo de ejecución: {time.time() - t:.2f} segundos")
```
Las 3 corrutinas "duermen" a la vez dentro de un mismo hilo → ~1 s frente a 3 s.

### 3.6 Ejercicio: tres tareas hasta superar un umbral
Tres tareas generan números aleatorios hasta superar su umbral (distinto en cada una); si no lo superan, duermen un tiempo (simula E/S).
```python
import asyncio, random

async def generador(nombre, umbral):
    intentos = 0
    while True:
        intentos += 1
        n = random.random()
        print(f"{nombre}: intento {intentos}, valor {n:.3f}")
        if n > umbral:
            print(f"{nombre} alcanzó el umbral {umbral}")
            return intentos
        await asyncio.sleep(random.uniform(0.5, 1.5))

async def main():
    tareas = [
        asyncio.create_task(generador("Tarea A", 0.8)),
        asyncio.create_task(generador("Tarea B", 0.9)),
        asyncio.create_task(generador("Tarea C", 0.85)),
    ]
    resultados = await asyncio.gather(*tareas)
    print("Intentos totales:", resultados)

asyncio.run(main())
```

---

## 4. Patrones avanzados con `asyncio`

### 4.1 Encadenamiento de corrutinas
Una corrutina espera a otra con `await` (base de la composición en asyncio). La corrutina "padre" delega trabajo en la "hija" **sin bloquear el hilo**; mientras tanto el event loop atiende otras tareas.

**Ejercicio: hamburguesería** — hamburguesa = carne + extra. Primero se cocina la carne (3 s), después se añade el extra (1 s). Cocineros "infinitos"; la única restricción es que la carne esté cocinada antes del extra. Pedidos precargados.
```python
import asyncio

async def cocinar_carne(tipo):
    print(f"Cocinando carne de {tipo}...")
    await asyncio.sleep(3)
    print(f"Carne de {tipo} lista.")
    return tipo

async def añadir_extra(tipo, extra):
    print(f"Añadiendo {extra} a la hamburguesa de {tipo}...")
    await asyncio.sleep(1)
    print(f"Hamburguesa de {tipo} con {extra} lista para servir.")
    return f"Hamburguesa de {tipo} con {extra}"

async def preparar_hamburguesa(tipo, extra):
    tipo_carne = await cocinar_carne(tipo)            # 1.ª fase
    return await añadir_extra(tipo_carne, extra)      # 2.ª fase (solo tras la 1.ª)

async def main():
    pedidos = [
        preparar_hamburguesa("ternera", "queso"),
        preparar_hamburguesa("pollo", "bacon"),
        preparar_hamburguesa("vegetal", "aguacate"),
    ]
    resultados = await asyncio.gather(*pedidos)
    for r in resultados:
        print(" -", r)

asyncio.run(main())
```
Dentro de una hamburguesa las fases son **secuenciales**; entre hamburguesas, **concurrentes** (≈ 4 s en total). Patrón típico de *pipelines*, procesado por etapas y composición de operaciones de red.

### 4.2 Colas asíncronas (`asyncio.Queue`): productor–consumidor
Permiten coordinar tareas **sin locks ni semáforos explícitos**. Uno o varios **productores** añaden elementos; uno o varios **consumidores** los extraen y procesan. Nadie necesita saber cuántos productores/consumidores hay → **diseño desacoplado**.

| Operación | Descripción |
|---|---|
| `await queue.put(item)` | Añade un elemento; si la cola tiene tamaño máximo y está llena, espera hueco. |
| `item = await queue.get()` | Extrae un elemento; si está vacía, la corrutina se suspende hasta que haya uno. |
| `queue.task_done()` | Notifica que un elemento extraído **ya se procesó** por completo. |
| `await queue.join()` | Bloquea hasta que **todas** las tareas encoladas se hayan completado. |

Cada `put()` incrementa un contador interno de tareas pendientes; cada `task_done()` lo decrementa; `join()` se desbloquea cuando llega a **cero** (solo cuenta lo marcado con `task_done()`).

**Ejercicio: hamburguesería con colas** — clientes (productores) meten pedidos; cocineros (consumidores) los preparan concurrentemente.
```python
import asyncio, random

async def productor(queue, n_pedidos):
    for i in range(1, n_pedidos + 1):
        pedido = (random.choice(["ternera", "pollo", "vegetal"]),
                  random.choice(["queso", "bacon", "aguacate"]))
        await queue.put(pedido)
        print(f"Cliente: nuevo pedido {pedido}")
        await asyncio.sleep(random.uniform(0.1, 0.5))     # tiempo entre pedidos
    print("No hay más pedidos.")

async def consumidor(nombre, queue):
    while True:                                           # bucle infinito: se cancela al final
        tipo, extra = await queue.get()
        print(f"{nombre}: preparando hamburguesa de {tipo} con {extra}...")
        await asyncio.sleep(random.uniform(2, 4))         # tiempo de preparación
        print(f"{nombre}: hamburguesa de {tipo} con {extra} lista.")
        queue.task_done()

async def main():
    queue = asyncio.Queue()
    productores = [asyncio.create_task(productor(queue, 5))]
    consumidores = [asyncio.create_task(consumidor(f"Cocinero {i+1}", queue)) for i in range(3)]

    await asyncio.gather(*productores)    # esperar a que se generen todos los pedidos
    await queue.join()                    # esperar a que se procesen todos
    for c in consumidores:
        c.cancel()                        # finalizar consumidores

asyncio.run(main())
```
Patrón escalable y robusto, muy usado en servidores asíncronos, mensajería, pipelines de datos y sistemas distribuidos.

> El enunciado original habla de 10 productores con *n* pedidos cada uno; el código de ejemplo crea 1 productor (basta con añadir más tareas `productor` a la lista).

### 4.3 Ejercicio avanzado: el torneo de ajedrez con colas
Cada partida es un **diccionario** (`board_id`, `moves_done`, `done`). Profesional y amateurs son **corrutinas** que coordinan turnos con `asyncio.sleep` y **dos colas** (`ready_for_pro`, `ready_for_amateur`) por las que se pasan las partidas al jugador contrario tras cada movimiento. Tiempos escalados para acelerar la simulación.

```python
import asyncio, time

N_TABLEROS = 24
PRO_MOVE_SEC = 0.05          # tiempo del profesional por jugada (escalado)
AMATEUR_MOVE_SEC = 0.55      # tiempo del amateur por jugada (escalado)
TOTAL_MOVES = 60

def is_pro_turn(game):
    return (game["moves_done"] % 2) == 0       # el pro mueve en los movimientos pares

async def professional(ready_for_pro, ready_for_amateur):
    while True:
        game = await ready_for_pro.get()
        if not game["done"]:
            if is_pro_turn(game):
                await asyncio.sleep(PRO_MOVE_SEC)
                game["moves_done"] += 1
                print(f"Pro mueve en tablero {game['board_id']} -> mov {game['moves_done']}/{TOTAL_MOVES}")
                if game["moves_done"] >= TOTAL_MOVES:
                    game["done"] = True
                    print(f"Tablero {game['board_id']} terminado por el Pro")
                else:
                    await ready_for_amateur.put(game)
            else:
                await ready_for_amateur.put(game)
        ready_for_pro.task_done()

async def amateur_worker(name, ready_for_amateur, ready_for_pro):
    while True:
        game = await ready_for_amateur.get()
        if not game["done"]:
            if not is_pro_turn(game):
                await asyncio.sleep(AMATEUR_MOVE_SEC)
                game["moves_done"] += 1
                print(f"{name} mueve en tablero {game['board_id']:02d} -> mov {game['moves_done']}/{TOTAL_MOVES}")
                if game["moves_done"] >= TOTAL_MOVES:
                    game["done"] = True
                    print(f"Tablero {game['board_id']:02d} terminado por el Amateur")
                else:
                    await ready_for_pro.put(game)
            else:
                await ready_for_pro.put(game)
        ready_for_amateur.task_done()

async def run_tournament():
    t0 = time.time()
    print("Iniciando torneo: ")
    ready_for_pro = asyncio.Queue()
    ready_for_amateur = asyncio.Queue()

    games = [{"board_id": i + 1, "moves_done": 0, "done": False} for i in range(N_TABLEROS)]
    for g in games:
        await ready_for_pro.put(g)             # empieza moviendo el profesional

    pro_task = asyncio.create_task(professional(ready_for_pro, ready_for_amateur))
    amateurs = [asyncio.create_task(amateur_worker(f"Amateur-{i+1}", ready_for_amateur, ready_for_pro))
                for i in range(N_TABLEROS)]    # un worker por tablero = 24 amateurs

    await ready_for_pro.join()                 # comprobar que las colas se vacían
    await ready_for_amateur.join()

    pro_task.cancel()
    for t in amateurs:
        t.cancel()

    print("Torneo finalizado")
    print(f"Tiempo total simulado: {time.time() - t0}s")

if __name__ == "__main__":
    asyncio.run(run_tournament())
```
Idea clave: **el pro es una sola corrutina (un único "jugador") que atiende las partidas según llegan a su cola**, mientras los amateurs "piensan" en paralelo → se reproduce el ahorro de tiempo del ejemplo teórico.

---

## 5. Librerías que usan `asyncio`

Envuelven operaciones potencialmente bloqueantes (red, disco) con primitivas `async/await` sobre un único event loop; a menudo parcialmente en C para mínima sobrecarga.

- **`aiohttp`** (cliente HTTP): peticiones HTTP(S) no bloqueantes, *connection pooling*, *timeouts*, streaming por trozos y control de concurrencia a gran escala.
- **`aiofiles`** (E/S de ficheros): lecturas/escrituras asíncronas delegando en *thread pools*, para que el hilo del event loop no se bloquee mientras el SO completa la operación.

### `aiohttp`
```bash
pip install aiohttp
```
```python
import asyncio, aiohttp

async def fetch_text(session: aiohttp.ClientSession, url: str):
    async with session.get(url) as resp:
        resp.raise_for_status()
        return await resp.text()                     # await de la corrutina

async def main(urls):
    timeout = aiohttp.ClientTimeout(total=30, connect=10, sock_read=20)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        texts = await asyncio.gather(*(fetch_text(session, u) for u in urls),
                                     return_exceptions=True)     # los errores se devuelven, no abortan
        for u, t in zip(urls, texts):
            if isinstance(t, Exception):
                print(f"[ERROR] {u}: {t}")
            else:
                print(f"[OK] {u}: {len(t)} chars")

asyncio.run(main(["https://example.org", "https://www.python.org"]))
```

### `aiofiles`
```bash
pip install aiofiles        # (el temario original indica por error "pip install aiohttp")
```
```python
import aiofiles, asyncio

async def write_bytes(path: str, data: bytes):
    async with aiofiles.open(path, "wb") as f:
        await f.write(data)

async def read_text(path: str) -> str:
    async with aiofiles.open(path, "r", encoding="utf-8") as f:
        return await f.read()

async def main():
    task = asyncio.create_task(write_bytes("myfile.txt", b"Hello world!"))
    await task

asyncio.run(main())
```

---

## 6. Resumen / ideas clave para repasar

1. **Concurrencia** = organizar varias tareas en progreso (estructura); **paralelismo** = ejecutarlas a la vez de verdad (ejecución, necesita varios núcleos).
2. Relaciones entre procesos: **independencia, competencia, cooperación**. Se resuelven con **sincronización** (condicional y exclusión mutua) y **comunicación** (variables compartidas o paso de mensajes).
3. Estados de proceso: **preparado, en ejecución, bloqueado**.
4. **Threads**: ligeros, comparten memoria → **condiciones de carrera**; se protegen con **`Semaphore`** o **`Lock`** (`with lock:`). `start()` / `join()`.
5. **GIL**: en CPython solo un hilo ejecuta bytecode a la vez → los hilos **no** aceleran tareas de CPU, sí las de E/S. Python 3.13 permite desactivarlo (experimental).
6. **`multiprocessing`**: procesos con memoria separada → paralelismo real; comunicación por `Pipe`/`Queue`; más costoso de crear.
7. **`asyncio`**: corrutinas (`async def` / `await`) en **un solo hilo** + **event loop**. Ideal para muchas esperas de E/S; no acelera cálculo.
8. Herramientas: `asyncio.run`, `create_task`, `gather`, `sleep`, `wait_for`, `Queue` (`put/get/task_done/join`).
9. Patrones: **encadenamiento de corrutinas** (dependencias secuenciales) y **productor–consumidor** con colas (desacoplado, escalable).
10. Librerías async: **`aiohttp`** (HTTP) y **`aiofiles`** (ficheros).

### Qué usar y cuándo

| Situación | Herramienta |
|---|---|
| Cálculo intensivo (CPU-bound) | `multiprocessing` |
| Pocas tareas con E/S rápida | `threading` |
| Muchas tareas de E/S lentas (red, BBDD) | `asyncio` |
| Evitar carreras en memoria compartida | `Lock` / `Semaphore` (hilos) · `Queue` (asyncio) · `Pipe`/`Queue` (procesos) |
