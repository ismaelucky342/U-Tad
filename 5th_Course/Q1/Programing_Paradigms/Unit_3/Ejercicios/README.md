# Ejercicios · Unidad 3

> PAPR · Programación concurrente: `threading`, `multiprocessing`, `asyncio`
> Basado en el temario de `Unidad_3.md`, con ampliaciones de examen.

Convención: cada `exNN/` contiene `README.md` (enunciado) y su solución
(`solucion.py` o `solucion.md`). Los scripts se ejecutan con:

```bash
python solucion.py
```

y comprueban lo importante con `assert`.

## Índice

| Carpeta | Tema | Temario | Tipo |
|---|---|---|---|
| [ex00](ex00/) | Conceptos: concurrencia vs paralelismo, estados, sincronización | §1 | Teoría |
| [ex01](ex01/) | Threads, condición de carrera, `Lock`, `Semaphore`, GIL | §2 | Código |
| [ex02](ex02/) | Productor-consumidor y sincronización avanzada (`Queue`, `Condition`, `Barrier`…) | §2 ampliado | Código |
| [ex03](ex03/) | `multiprocessing`: `Process`, `Pipe`, `Queue`, `Pool` | §2.5 | Código |
| [ex04](ex04/) | `asyncio` básico: corrutinas, `gather`, `wait_for`, cancelación | §3 | Código |
| [ex05](ex05/) | `asyncio` avanzado: colas, patrones, `aiohttp`/`aiofiles` | §4–§5 | Código |
| [examen](examen/) | Simulacro de examen de la Unidad 3 | Todas | Examen |

## Requisitos

- Python 3.9+.
- Solo biblioteca estándar. `aiohttp`/`aiofiles` son opcionales (ex05 incluye
  alternativas con `asyncio.to_thread`).
- En Windows, `multiprocessing` exige ejecutar siempre bajo
  `if __name__ == "__main__":`.

## Consejo de examen

Antes de elegir mecanismo pregúntate:

| Situación | Herramienta |
|---|---|
| Mucho cálculo (CPU-bound) | `multiprocessing` |
| Pocas tareas con E/S rápida | `threading` |
| Muchas tareas de E/S lentas | `asyncio` |
| Memoria compartida entre hilos | `Lock` / `Semaphore` |
| Comunicar procesos | `Queue` / `Pipe` |
| Coordinar corrutinas | `asyncio.Queue` / `Lock` / `Event` |
