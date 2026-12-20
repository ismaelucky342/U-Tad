# ex05 · Extra de examen: recursión, composición y decoradores

**Temario:** ampliación de la Unidad 1 · **Tipo:** código · **Dificultad:** ⭐⭐⭐

Este ejercicio no está literalmente en el temario, pero usa **todo** lo de la
unidad y añade piezas típicas de examen: recursión, memoización, currying,
composición general, decoradores y *gotchas* de mutabilidad.

Completa [`solucion.py`](solucion.py) y ejecútalo:

```bash
python solucion.py
```

## 5.1 · Recursión

1. `factorial_rec(n)` recursivo (caso base `n <= 1`).
2. `fib(n)` recursivo **sin** memo → cuenta cuántas llamadas hace para `fib(10)`.
3. `fib_memo(n)` con `functools.lru_cache` → compara el número de llamadas.
4. `suma_lista(lista)` recursiva sin `sum`.

## 5.2 · Composición y currying

1. `componer_varias(*funciones)` que componga N funciones (usa `reduce`).
   `componer_varias(f, g, h)(x) == f(g(h(x)))`.
2. `suma_curry(1)(2)(3) == 6`.
3. `potencia_curry(base)(exp)`.

## 5.3 · Ordenación avanzada

Dada `personas = [("Ana", 25), ("Luis", 25), ("Marta", 22), ("Pablo", 30)]`:

1. Ordena por edad ascendente y, a igualdad, nombre ascendente.
2. Ordena por edad descendente y nombre ascendente.
3. Comprueba que `sorted` es **estable**: ordena primero por nombre y luego por
   edad y explica el resultado.

## 5.4 · Mutabilidad (gotchas)

1. `a = [1, 2]; b = a; b.append(3)` → ¿qué vale `a`? ¿Por qué?
2. Copia superficial `c = a[:]` vs. copia profunda `copy.deepcopy` con
   `[[1], [2]]`.
3. Argumento por defecto mutable: demuestra el bug y arréglalo.

## 5.5 · Decoradores

1. `@registrar`: imprime `f(args) -> resultado` cada vez que se llama.
2. `@contar_llamadas`: añade el atributo `llamadas` a la función.
3. `memoizar` propio (diccionario interno) que acelere `fib`.

## 5.6 · Generadores perezosos

Implementa `naturales()` (generador infinito) y `tomar(n, iterable)`, y obtén
`[0, 1, 2, 3, 4]`. Prueba que el generador es **perezoso**: nunca materializa
más de lo pedido.
