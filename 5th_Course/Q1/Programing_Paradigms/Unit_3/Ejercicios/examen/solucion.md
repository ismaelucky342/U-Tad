# Examen Unidad 3 · Solución de teoría y P5

## 1 · Concurrencia vs paralelismo

- **Concurrencia**: organizar/gestionar varias tareas en progreso a la vez
  (puede ser un solo núcleo alternando). Ej.: un event loop atendiendo 1000
  conexiones.
- **Paralelismo**: ejecutar varias tareas físicamente al mismo tiempo (varios
  núcleos/CPU). Ej.: 4 procesos calculando hashes en 4 núcleos.
- **Ambos**: un programa estructurado en tareas concurrentes que el SO reparte
  entre varios núcleos.

## 2 · Estados de proceso

**Preparado** (listo, sin CPU), **en ejecución** (usa el procesador) y
**bloqueado** (espera un suceso externo: E/S, lock…). Los gestiona el
**planificador** del sistema operativo según prioridades y políticas.

## 3 · Condición de carrera

Dos hilos acceden sin sincronizar a un recurso compartido y el resultado
depende del orden de ejecución. Se evita con **exclusión mutua** (`Lock`,
`Semaphore`), **paso de mensajes** (`Queue`, `Pipe`) o inmutabilidad.

## 4 · GIL

En CPython, un único hilo ejecuta bytecode Python a la vez. En tareas de CPU no
hay paralelismo con hilos (más hilos incluso empeoran por cambios de contexto).
En E/S el GIL se libera mientras se espera, así que otros hilos avanzan.
`multiprocessing` evita el GIL con intérpretes separados.

## 5 · Elección

- `threading`: pocas tareas con E/S rápida o esperas cortas; memoria compartida.
- `multiprocessing`: cálculo intensivo (CPU-bound) y paralelismo real.
- `asyncio`: muchas tareas de E/S lentas (red, BBDD) con poca CPU.

## 6 · Sincronización y modelos

- **Condicional**: esperar a que se cumpla una condición (consumidor sin datos).
- **Exclusión mutua**: solo uno accede a la sección crítica a la vez.
- **Variables compartidas**: memoria común; primitivas `Lock`, `Semaphore`,
  monitores/condiciones.
- **Paso de mensajes**: `Queue`, `Pipe`; asíncrono, síncrono o RPC.

## 7 · Interbloqueo

Dos o más procesos se esperan circularmente sin poder avanzar. Condiciones
(Coffman): exclusión mutua, retención y espera, sin expropiación y espera
circular. Se evita con **orden global de adquisición**, `timeout` + reintento,
o evitando retener un recurso mientras se espera otro.

## 8 · asyncio

- **Event loop**: bucle que decide qué corrutina lista se ejecuta.
- **`create_task`**: programa una corrutina como `Task` concurrente (cancelable).
- **`gather`**: espera a todos los awaitables y devuelve sus resultados en el
  orden de los argumentos (con `return_exceptions=True` devuelve errores como
  valores).
- **`wait_for(aw, t)`**: lanza `TimeoutError` si se supera `t` segundos.

## P5 · Caza el bug

1. Falta `h.join()`: el hilo no daemon puede seguir, pero el programa principal
   no espera; si es daemon, muere al terminar el principal.
2. `time.sleep` **bloquea el hilo del event loop**: ninguna otra corrutina
   avanza durante ese segundo. Se usa `await asyncio.sleep(1)`.
3. Si se lanza una excepción antes de `release`, el lock queda adquirido para
   siempre (deadlock). Solución: `with lock:` o `try/finally: lock.release()`.
