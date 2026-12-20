# Ejercicios · Unidad 2

> PAPR · Programación reactiva (RxPY) + Tkinter + Kafka
> Basado en el temario de `Unidad_2.md` / `unit_2.md`.

Convención: cada `exNN/` contiene `README.md` (enunciado) y su solución
(`solucion.py` o `solucion.md`). Los ejercicios de código se autocomprueban con
`assert` al ejecutarse.

## Índice

| Carpeta | Tema | Temario | Tipo |
|---|---|---|---|
| [ex00](ex00/) | Del imperativo al reactivo: Observer y marble diagrams | §1 | Teoría |
| [ex01](ex01/) | RxPY básico: `create`, `of`, `from_`, Observer | §2.1–§2.2 | Código |
| [ex02](ex02/) | Pipes y operadores: transformación, combinación y errores | §2.3–§2.5 | Código |
| [ex03](ex03/) | Interfaces gráficas con Tkinter | §3 | Código/GUI |
| [ex04](ex04/) | Kafka + integración reactiva/GUI (simulada) | §4 | Código |
| [examen](examen/) | Simulacro de examen de la Unidad 2 | Todas | Examen |

## Requisitos

- Python 3.9+.
- `pip install rx` para `ex01`, `ex02` y la parte Rx del examen.
- Tkinter (incluido con Python si instalaste `tcl/tk`).
- `kafka-python` **solo** si quieres probar contra un Kafka real; `ex04` incluye un
  simulador sin dependencias.

## Ejecución

Cada ejercicio se ejecuta desde su propia carpeta:

```bash
cd ex01 && python solucion.py          # RxPY básico
cd ../ex02 && python solucion.py       # operadores
cd ../ex03 && python solucion.py smoke # Tkinter (o basico, grid, calculadora…)
cd ../ex04 && python solucion.py       # Kafka simulado + Rx
cd ../ex04 && python solucion.py --gui # GUI (o --gui --smoke)
```
