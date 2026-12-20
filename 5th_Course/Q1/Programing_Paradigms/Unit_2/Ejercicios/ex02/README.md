# ex02 · Operadores y pipes

**Temario:** Unidad 2 §2.3–§2.5 · **Tipo:** código · **Dificultad:** ⭐⭐⭐

Requisito: `pip install rx`. Ejecuta:

```bash
python solucion.py
```

## Objetivos

- Encadenar operadores con `pipe` sin tocar el observable original.
- Conocer operadores de transformación, combinación, agregación y errores.
- Traducir un marble diagram a código.

## 2.1 · Transformación y filtrado

Con `of(1, 2, 2, 3, 1, 4)` comprueba:

1. `distinct()` → elimina valores ya emitidos (global).
2. `distinct_until_changed()` → elimina solo repeticiones **consecutivas**.
3. `take(3)` y `skip(2)`.
4. `scan(lambda acc, x: acc + x, 0)` → emite el acumulado en cada paso.

## 2.2 · Combinación

1. `merge(of(1, 2), of(3, 4))` y `concat(of(1, 2), of(3, 4))`: ¿qué emiten?
2. `zip(of(1, 2, 3), of("a", "b"))`: ¿cuántos pares salen y por qué?
3. `start_with("inicio")` sobre `of(2, 3)`.
4. `combine_latest` con dos `Subject`: emite combinaciones cuando cualquiera cambia.

## 2.3 · Agregación

1. `reduce(lambda acc, x: acc + x, 0)` sobre `of(1, 2, 3)`.
2. `to_list()` sobre `of(1, 2, 3)`.
3. Explica la diferencia entre `scan` y `reduce`.

## 2.4 · Errores

1. Un observable que lanza una excepción en `map` y se recupera con `catch`.
2. Un observable "flaky" que falla las dos primeras suscripciones y a la tercera
   funciona: resuélvelo con `retry(3)` y comprueba que hubo 3 intentos.

## 2.5 · Caso integrador: catálogo de películas

Con `PELICULAS` (lista local de diccionarios, sin red):

- Filtra solo `Type == "movie"`.
- Formatea `(imdbID) - Title (Year)`.
- Recoge el resultado y compruébalo.

## 2.6 · Del marble al código

Escribe el pipeline que produce cada salida:

1. `-1-2-3-4-|` → `-2-4-6-8-|`
2. `-a-b-c-|` → `-a-b|`
3. `-1-2-3-4-|` → `---2---4-|`
4. `-1-1-2-1-2-3-|` → `-1---2---3-|`
5. `-1-2-3-|` → `-1-3-6-|`

## 2.7 · `flat_map`

De `of(1, 2, 3)`, para cada número emite una secuencia `of(x, x*10)` y aplánala.
Resultado esperado: `[1, 10, 2, 20, 3, 30]`.

## Preguntas

1. ¿`pipe` modifica el observable original o devuelve uno nuevo?
2. Diferencia entre `merge`, `concat`, `zip` y `combine_latest`.
3. `scan` vs. `reduce`.
4. ¿`catch` vs. `retry`?
5. ¿Qué operador usarías para "solo cuando el usuario deja de escribir"? ¿Y para
   "ignora valores repetidos consecutivos"?
