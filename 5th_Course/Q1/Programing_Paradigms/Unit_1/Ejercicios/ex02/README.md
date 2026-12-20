# ex02 · Funciones puras, inmutabilidad y primera clase

**Temario:** Unidad 1 §6.1–§6.2 · **Tipo:** código · **Dificultad:** ⭐⭐☆

Completa las funciones de [`solucion.py`](solucion.py) (o escribe tu propia
versión desde cero) y ejecuta:

```bash
python solucion.py
```

El script valida cada función con `assert`; si no salta ningún error, todo está
correcto.

## Objetivos

- Distinguir **función pura** de función con efectos secundarios.
- Tratar funciones como **objetos de primera clase** (asignar, guardar, pasar, devolver).
- Usar **closures** para fabricar funciones.

## 2.1 · Clasificación (razona en el README de tu solución)

Indica si cada función es pura o no y por qué:

```python
def f1(xs):      return sorted(xs)
def f2(xs):      xs.sort(); return xs
def f3():        print("hola")
def f4(n):       return n * 2
def f5():        global contador; contador += 1; return contador
```

## 2.2 · Implementa en `solucion.py`

1. `invertir(texto)` → cadena invertida, **pura**.
2. `componer(f, g)` → devuelve `h` tal que `h(x) == f(g(x))`.
3. `multiplicador(n)` → closure que devuelve una función `x -> x * n`.
4. `contador()` → devuelve una función que incrementa y devuelve un contador
   interno (usa `nonlocal`). ¿Es pura? Justifícalo.
5. `aplicar_todas(funciones, valor)` → aplica en orden cada función al valor.
6. `sin_mutar(lista)` → devuelve una lista nueva ordenada y sin duplicados,
   **sin modificar la original**.
7. `despachador(tabla)` → dada una tabla `{"clave": funcion}`, devuelve una
   función `(clave, *args)` que despacha a la función correspondiente o lanza
   `KeyError` con un mensaje claro.
8. `arreglar_default(x, acumulado=None)` → evita el clásico bug de argumento
   mutable por defecto.

## 2.3 · Preguntas de examen

1. ¿Por qué una función pura es más fácil de testear y de paralelizar?
2. `otro_nombre = func` frente a `otro_nombre = func()`: ¿qué diferencia hay?
3. ¿Qué imprime `print(otro_nombre)` si se asignó sin paréntesis?
4. ¿En qué se diferencia una closure de una función normal?
5. ¿Qué es un efecto secundario? Da dos ejemplos.
