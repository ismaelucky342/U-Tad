# ex03 · multiprocessing

**Temario:** Unidad 3 §2.5 · **Tipo:** código · **Dificultad:** ⭐⭐⭐

Ejecuta:

```bash
python solucion.py
```

> En Windows/macOS cada proceso arranca de cero: define funciones de primer
> nivel (picklables) y protege la ejecución con `if __name__ == "__main__":`.

## Objetivos

- Crear procesos con `Process` y esperarlos con `join`.
- Comunicar procesos con `Queue` y `Pipe` (no comparten memoria).
- Paralelizar con `Pool` y `ProcessPoolExecutor`.
- Compartir estado controlado con `Value` + `Lock`.
- Comparar empíricamente **hilos vs procesos** en tareas CPU-bound.

## 3.1 · Procesos básicos

Lanza dos procesos que envíen `(nombre, pid)` a una `Queue`. Comprueba que
llegan los dos nombres y que los PID son distintos del principal y entre sí.

## 3.2 · Ping-pong con `Pipe`

- Proceso A: envía `"ping"` y espera respuesta.
- Proceso B: recibe, responde `"pong"`.
- Cada proceso anota lo que recibió en una `Queue` para que el padre pueda
  comprobarlo: A recibió `"pong"`, B recibió `"ping"`.

Cierra los extremos del pipe en el padre tras lanzar los procesos.

## 3.3 · Productor-consumidor entre procesos

Un proceso productor mete `1…5` y `None`; un consumidor suma hasta `None` y
escribe el total en otra cola. Comprueba que el total es 15.

## 3.4 · Pool

Con `Pool(4)`, calcula los cuadrados de `range(10)` y comprueba la lista exacta.

## 3.5 · Estado compartido

`Value("i", 0)` + `Lock` de `multiprocessing`: 4 procesos incrementan 1000
veces cada uno. El resultado final debe ser exactamente 4000.

## 3.6 · ProcessPoolExecutor

Lanza 4 tareas `n*n`, recoge resultados con `as_completed` y comprueba que no
falta ninguno.

## 3.7 · CPU-bound: secuencial vs hilos vs procesos

Cuenta atrás de 4 000 000 de números, 4 tareas:

1. secuencial,
2. 4 hilos,
3. 4 procesos (`Pool`).

Mide tiempos y comprueba que **los procesos ganan**. Explica el papel del GIL.
