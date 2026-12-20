# ex05 · asyncio avanzado

**Temario:** Unidad 3 §4–§5 · **Tipo:** código · **Dificultad:** ⭐⭐⭐⭐

Ejecuta:

```bash
python solucion.py
```

`aiohttp`/`aiofiles` son opcionales: si no están instalados se usan alternativas
con `asyncio.to_thread` (misma idea: no bloquear el event loop).

## Objetivos

- Encadenar corrutinas con dependencias secuenciales dentro de un flujo concurrente.
- Coordinar tareas con `asyncio.Queue` (`put/get/task_done/join`).
- Reproducir un sistema de turnos (torneo de ajedrez).
- Limitar concurrencia con `asyncio.Semaphore` y sincronizar con `Lock`/`Event`.
- Usar `aiohttp` y `aiofiles` (o sus alternativas no bloqueantes).

## 5.1 · Hamburguesería encadenada

Cada hamburguesa: cocinar carne (0.3 s) **y después** añadir extra (0.1 s).
Prepara 3 a la vez con `gather`. Debe tardar ~0.4 s (no 1.2 s) porque las fases
de distintas hamburguesas se solapan. Comprueba el umbral de tiempo y los
resultados.

## 5.2 · Productor-consumidor con `asyncio.Queue`

1 productor mete 10 ítems; 3 consumidores los procesan con `await sleep(0.01)`
y `task_done()`. Espera con `join()` y cancela los consumidores al final.
Comprueba que cada ítem se procesó una sola vez.

Pregunta: ¿por qué los consumidores se cancelan y no se dejan en `get()`?

## 5.3 · Torneo de ajedrez (simulación)

Escala reducida del ejemplo del temario: 4 tableros, 10 movimientos, tiempos
`pro=0.005 s` y `amateur=0.02 s`.

- Dos colas: `ready_for_pro` y `ready_for_amateur`.
- El profesional es **una** corrutina; hay un amateur por tablero.
- Tras cada movimiento, el tablero pasa a la cola del contrario.
- Al final: `join()` de ambas colas, cancelar workers y comprobar que las
  4 partidas terminaron con 10 movimientos.

## 5.4 · Descargas HTTP locales

1. `descargar(url)`: usa `aiohttp` si está instalado; si no,
   `asyncio.to_thread(urllib...)`.
2. Levanta un servidor HTTP local en un hilo (puerto 0) y descarga 3 URLs con
   `gather`. Comprueba el contenido y apaga el servidor.
3. `sem = Semaphore(2)` limitando 6 descargas simuladas: el máximo de activas
   debe ser exactamente 2.

## 5.5 · Ficheros con `aiofiles` (o `to_thread`)

`escribir(path, texto)` y `leer(path)` de forma asíncrona. Escribe, lee y
comprueba el round-trip en `/tmp` o en el directorio temporal del sistema.

## 5.6 · `asyncio.Lock`

10 tareas incrementan un contador con `await asyncio.sleep(0)` entre leer y
escribir:

- Sin lock: se pierden actualizaciones.
- Con lock: el resultado es exactamente 10.

## 5.7 · `Event` y errores en `gather`

1. Una tarea espera a `evento.wait()`; comprueba que no termina antes de
   `evento.set()` y que termina después.
2. `gather(wait_for(sleep(1), 0.05), sleep(0.01), return_exceptions=True)`:
   comprueba que el primer resultado es `TimeoutError` y el segundo `None`.
