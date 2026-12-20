# Examen · Unidad 1

**Duración sugerida:** 90 minutos · **Puntuación total:** 10 puntos
**Material:** apuntes cerrados. Python permitido solo para la parte práctica.

- Teoría → responde en papel (solución: [`solucion.md`](solucion.md)).
- Práctica → implementa en un `.py` y compara con [`solucion.py`](solucion.py).

---

## Parte I · Teoría (3 puntos · 0,5 por pregunta)

1. Define **paradigma de programación** y diferencia **imperativo** de
   **declarativo** con un ejemplo de código para cada uno.
2. Enuncia el **teorema de Böhm-Jacopini** y explica qué problema resolvió
   frente al `goto`.
3. ¿Qué es una **función pura**? ¿Por qué facilita el paralelismo?
4. Explica la diferencia entre `outer(inner)` y `outer(inner())`.
5. ¿Qué devuelve cada operador: `map`, `filter`, `reduce`? ¿Cuáles son
   **perezosos** y qué implica eso?
6. Un sistema reactivo debe ser R-R-E-M. ¿Qué significa cada propiedad?

## Parte II · Práctica (7 puntos)

### P1 · Pipeline funcional (1,5 pts)

Implementa `normalizar_y_filtrar(palabras)`:

- Elimina espacios y pasa a minúsculas cada palabra (`map`).
- Quita duplicados.
- Ordena por longitud **descendente** usando `key` y **sin** `reverse=True`.
- Sin bucles `for/while`.

Ejemplo: `[" Hola", "mundo", "HOLA ", "python"]` → `["python", "mundo", "hola"]`
(empates resueltos por orden alfabético).

### P2 · Closure validadora (2 pts)

Implementa `crear_validador(criterio, mensaje)` que reciba una función
`criterio(valor) -> bool` y devuelva una función `validar(valor)` que:

- Devuelva `(True, "")` si el criterio se cumple.
- Devuelva `(False, mensaje)` si no.
- Lance `TypeError` si `valor` no es `str`.

Crea con ella al menos dos validadores: longitud ≥ 3 y que empiece por mayúscula.
Aplícalos a varios valores.

### P3 · Petición con callbacks (2 pts)

Implementa `pedir_json(url, on_success, on_error, http_get)`:

- `http_get(url)` devuelve `(status_code, content)`.
- Si `200`, parsea el JSON y llama `on_success(diccionario)`.
- Si no, `on_error(f"HTTP {status_code}")`.
- Sin imprimir nada dentro.

Úsala con un `http_get` falso para mostrar el título de una película y su
póster (encadena una segunda petición con callbacks). Demuestra también el
camino de error.

### P4 · `reduce` en una pasada (1,5 pts)

Implementa `estadisticas(numeros)` con **un solo** `reduce` que devuelva:

```python
{"n": 4, "suma": 10, "media": 2.5, "min": 1, "max": 4}
```

Sin usar `sum`, `len`, `min` ni `max`. Para lista vacía, devuelve
`{"n": 0}`.

### P5 · Caza el bug (1 pt)

```python
def anadir(pedido, lista=[]):
    lista.append(pedido)
    return lista

a = [1, 2]
b = a
b.append(3)
```

1. ¿Qué devuelve `anadir("x")` y luego `anadir("y")`? ¿Por qué?
2. ¿Cuánto vale `a` después de `b.append(3)`? ¿Por qué?
3. Corrige ambas cosas manteniendo la misma interfaz.
