# Examen Unidad 1 · Solución de la teoría

## 1 · Paradigma

**Paradigma de programación:** modelo que define un estilo fundamental de
programar y sirve de base para avanzar en el desarrollo de software. Ofrece
abstracciones (funciones, objetos, flujos…) que nos aíslan de la arquitectura.

**Imperativo** = *cómo*: pasos que modifican el estado.
```python
res = []
for x in lista:
    if x > 100:
        res.append(x)
```
**Declarativo** = *qué*: se describe el resultado; la implementación decide el cómo.
```python
res = list(filter(lambda x: x > 100, lista))
```

## 2 · Böhm-Jacopini

Toda función computable puede expresarse con tres estructuras: **secuencia**,
**selección** (`if/else`) e **iteración** (`while/for`). Sustituyó el abuso de
`goto` (saltos incontrolados) causante del *código espagueti*: flujo
ininteligible, difícil de depurar y mantener. Menos saltos → programas más
claros y coste de mantenimiento menor.

## 3 · Función pura

Devuelve siempre lo mismo para las mismas entradas y no tiene efectos
secundarios. Al no compartir estado mutable ni depender de datos externos, dos
llamadas pueden ejecutarse en paralelo sin interferencias ni condiciones de
carrera.

## 4 · `outer(inner)` vs `outer(inner())`

- `outer(inner)` **pasa la función** como argumento (sin ejecutarla).
- `outer(inner())` **ejecuta primero** `inner` y pasa su **resultado**.

Solo la primera forma es programación funcional de orden superior.

## 5 · map / filter / reduce

| Operador | Qué hace | Devuelve | ¿Perezoso? |
|---|---|---|---|
| `map(f, it…)` | aplica `f` a cada elemento | iterador | Sí |
| `filter(f, it)` | deja los que cumplen `f` | iterador | Sí |
| `reduce(f, it[, init])` | combina por pares | un único valor | No (consume todo) |

La pereza implica que nada se evalúa hasta consumir el iterador (`list`, `for`,
`next`). Ventaja: no calcula de más y permite flujos infinitos combinados con
`islice`/`take`.

## 6 · R-R-E-M

- **Responsivo:** responde en unos tiempos acordados.
- **Resiliente:** sigue respondiendo aunque haya errores.
- **Elástico:** sigue respondiendo si aumenta la carga.
- **Orientado a mensajes:** componentes desacoplados que se comunican con
  mensajes asíncronos.
