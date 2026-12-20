# Examen · Unidad 3

**Duración sugerida:** 90 minutos · **Puntuación total:** 10 puntos

- Teoría y caza de bugs → [`solucion.md`](solucion.md)
- Práctica → [`solucion.py`](solucion.py)

---

## Parte I · Teoría (3 puntos · 0,5 por pregunta)

1. Diferencia **concurrencia** y **paralelismo**. Pon un ejemplo de cada uno y
   otro en el que se den ambos.
2. Enumera los **estados de un proceso** y explica quién los gestiona.
3. ¿Qué es una **condición de carrera**? Menciona dos formas de evitarla.
4. ¿Qué es el **GIL**? ¿Por qué los hilos ayudan en E/S pero no en CPU?
5. Completa el criterio de elección: `threading` para…, `multiprocessing` para…,
   `asyncio` para…
6. **Sincronización condicional** vs **exclusión mutua**: define y ejemplifica.
   ¿Qué dos modelos de concurrencia existen y qué primitivas usa cada uno?
7. ¿Qué es un **interbloqueo**? ¿Qué condiciones se necesitan y cómo se evita?
8. En `asyncio`: ¿qué es el **event loop**, qué hace `create_task`, qué espera
   `gather` y qué lanza `wait_for` si se agota el tiempo?

## Parte II · Práctica (7 puntos)

### P1 · Arregla la carrera (1,5 pts)

```python
class Contador:
    def __init__(self):
        self.valor = 0
    def incrementar(self):
        actual = self.valor
        time.sleep(0)          # cede el GIL entre leer y escribir
        self.valor = actual + 1
```

Dos hilos incrementan 1000 veces cada uno. Con el código tal cual se pierden
actualizaciones. Arréglalo con `Lock` y comprueba que el resultado es 2000.
Explica por qué `time.sleep(0)` hace visible el problema.

### P2 · Productor-consumidor (2 pts)

- `Queue(maxsize=3)`.
- 2 productores (A y B) × 5 ítems: `("A", 1)…`, `("B", 1)…`.
- 3 consumidores; un centinela `None` por consumidor tras los productores.
- Cada consumidor procesa, añade a una lista compartida (con lock) y hace `task_done()`.
- Al final: `join()` y comprobación de que los 10 ítems se procesaron una sola vez.

### P3 · Procesos (1,5 pts)

1. Con `Pool(4)`, calcula `[n*n for n in range(10)]` y su suma.
2. Mide una tarea CPU-bound (4 tareas de cuenta atrás) en secuencial vs `Pool`.
   Comprueba que los procesos son más rápidos y explica en una frase por qué
   con hilos no lo serían.

### P4 · asyncio (1,5 pts)

Con `Semaphore(2)` limita 4 tareas `sleep(0.02)` que devuelven su nombre.
Añade al `gather` una quinta tarea `sleep(1)` con `wait_for(timeout=0.1)` y
`return_exceptions=True`.

Comprueba:
- las 4 tareas devuelven su nombre en orden de argumentos,
- el hueco de la tarea lenta contiene un `TimeoutError`,
- el máximo de tareas simultáneas con semáforo no superó 2.

### P5 · Caza el bug (0,5 pts)

1. `h = Thread(target=tarea); h.start()` y el programa termina sin haber
   terminado el hilo. ¿Qué falta?
2. Dentro de una corrutina se hace `time.sleep(1)`. ¿Qué problema hay?
3. `lock.acquire()` dentro de un `try` que lanza excepción antes de
   `lock.release()`. ¿Qué se pierde y cómo se arregla?
