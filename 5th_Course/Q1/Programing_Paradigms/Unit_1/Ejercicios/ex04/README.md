# ex04 · lambda, map, filter y reduce

**Temario:** Unidad 1 §6.4–§6.5 · **Tipo:** código · **Dificultad:** ⭐⭐☆

Completa [`solucion.py`](solucion.py) y ejecútalo:

```bash
python solucion.py
```

## Objetivos

- Usar `lambda` donde aporta (y no donde oscurece).
- Dominar `map`, `filter` y `reduce`, incluida la **pereza** de `map`/`filter`.
- Encadenar operadores funcionales como un pipeline.

## 4.1 · lambdas

1. Invierte una cadena con una lambda y úsala directamente.
2. Media de tres números.
3. Comprueba con `callable()` si una lambda es invocable.

## 4.2 · map

1. Triplica `[1, 3, 5, 6, 2, 10]`.
2. Convierte números a string y únelos con `"+"`: `1+2+3+4+5`.
3. `map` con **varios iterables**: suma elemento a elemento `[1,2,3]`,
   `[10,20,30]`, `[100,200,300]`.
4. Demuestra la **pereza**: crea un `map` con una función que imprime al
   ejecutarse, observa que no imprime nada hasta consumirlo.

## 4.3 · filter

1. Pares de `range(20)`.
2. Valores > 100 de `[1, 111, 2, 222, 3, 333]`.
3. Palabras en MAYÚSCULAS de `["cat","Cat","CAT","dog","Dog","DOG"]` usando
   `str.isupper` (¡sin paréntesis!).

## 4.4 · reduce

1. Suma de `[1, 2, 3, 4, 5]`.
2. Concatenación de `["cat", "dog", "hedgehog"]`.
3. Máximo de una lista.
4. Factorial de `n`.
5. Aplanar listas anidadas: `[[1,2],[3],[4,5]] -> [1,2,3,4,5]`.
6. Contador de palabras como diccionario: `["a","b","a"] -> {"a":2,"b":1}`.

## 4.5 · Pipelines (lo que cae en examen)

1. Suma de los cuadrados de los números pares de una lista.
2. A partir de `ventas = [("libro", 12.5), ("curso", 40), ("libro", 7.5)]`,
   calcula el total facturado por categoría con `reduce` (diccionario).
3. Media de una lista con `reduce` (sin `sum`/`len`).
4. Convierte todas las notas numéricas a texto `"APTO"/"NO APTO"` con `map` y
   quédate solo con los `"APTO"` con `filter`.
