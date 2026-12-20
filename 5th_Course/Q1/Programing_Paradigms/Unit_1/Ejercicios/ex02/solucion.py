#!/usr/bin/env python3
"""ex02 · Solución: funciones puras, inmutabilidad, primera clase y closures.

Ejecuta con: python solucion.py
"""

from collections.abc import Callable


# ---------------------------------------------------------------------------
# 2.2 · Funciones a implementar
# ---------------------------------------------------------------------------

def invertir(texto: str) -> str:
    """Cadena invertida (pura: no modifica la entrada)."""
    return texto[::-1]


def componer(f: Callable, g: Callable) -> Callable:
    """Devuelve h(x) = f(g(x))."""
    def h(x):
        return f(g(x))
    return h


def multiplicador(n: int) -> Callable[[int], int]:
    """Closure: x -> x * n."""
    def multiplicar(x: int) -> int:
        return x * n
    return multiplicar


def contador() -> Callable[[], int]:
    """Devuelve una función que incrementa un contador interno.

    No es pura: mantiene estado entre llamadas (efecto observable).
    """
    valor = 0

    def incrementar() -> int:
        nonlocal valor
        valor += 1
        return valor

    return incrementar


def aplicar_todas(funciones: list[Callable], valor):
    """Aplica en orden cada función al valor anterior."""
    resultado = valor
    for funcion in funciones:
        resultado = funcion(resultado)
    return resultado


def sin_mutar(lista: list[int]) -> list[int]:
    """Nueva lista ordenada y sin duplicados; la original no cambia."""
    return sorted(set(lista))


def despachador(tabla: dict[str, Callable]) -> Callable:
    """Devuelve una función que despacha por clave a una función de la tabla."""
    def despachar(clave: str, *args, **kwargs):
        if clave not in tabla:
            raise KeyError(f"Clave desconocida: {clave!r}. Disponibles: {sorted(tabla)}")
        return tabla[clave](*args, **kwargs)
    return despachar


def arreglar_default(x: int, acumulado: list[int] | None = None) -> list[int]:
    """Evita el bug de argumento mutable por defecto."""
    if acumulado is None:
        acumulado = []
    acumulado.append(x)
    return acumulado


# ---------------------------------------------------------------------------
# 2.1 · Clasificación: f1 pura · f2 NO (muta) · f3 NO (imprime) · f4 pura
#       f5 NO (estado global)
# ---------------------------------------------------------------------------

contador_global = 0


def f1(xs):
    return sorted(xs)


def f2(xs):
    xs.sort()
    return xs


def f3():
    print("hola")


def f4(n):
    return n * 2


def f5():
    global contador_global
    contador_global += 1
    return contador_global


def comprobar() -> None:
    # invertir
    assert invertir("abc") == "cba"
    assert invertir("") == ""
    original = "hola"
    invertir(original)
    assert original == "hola"          # no muta

    # componer
    doble_y_suma = componer(lambda x: x + 1, lambda x: x * 2)
    assert doble_y_suma(3) == 7        # (3*2)+1
    assert componer(str, len)([1, 2]) == "2"

    # multiplicador
    triple = multiplicador(3)
    assert triple(5) == 15
    assert multiplicador(10)(2) == 20
    assert triple(1) == 3              # la closure conserva n

    # contador
    c = contador()
    assert [c(), c(), c()] == [1, 2, 3]
    c2 = contador()
    assert c2() == 1                  # cada closure tiene su propio estado

    # aplicar_todas
    assert aplicar_todas([str, len], 12345) == 5
    assert aplicar_todas([], "sin funciones") == "sin funciones"

    # sin_mutar
    datos = [3, 1, 2, 3]
    resultado = sin_mutar(datos)
    assert resultado == [1, 2, 3]
    assert datos == [3, 1, 2, 3]       # intacta

    # despachador
    d = despachador({"doble": lambda x: x * 2, "saluda": lambda nombre: f"Hola {nombre}"})
    assert d("doble", 4) == 8
    assert d("saluda", "U-tad") == "Hola U-tad"
    try:
        d("no_existe")
        raise AssertionError("debía lanzar KeyError")
    except KeyError as e:
        assert "no_existe" in str(e)

    # arreglar_default
    assert arreglar_default(1) == [1]
    assert arreglar_default(2) == [2]  # ¡sin arrastrar el 1!
    mi_lista = [10]
    assert arreglar_default(20, mi_lista) == [10, 20]

    # primera clase: alias, lista y diccionario
    otro_nombre = invertir
    assert otro_nombre is invertir
    assert otro_nombre("ab") == invertir("ab")
    objetos = ["gato", invertir, 42]
    assert objetos[1]("hola") == "aloh"
    tabla = {"invertir": invertir, 7: "siete"}
    assert tabla["invertir"]("examen") == "nemaxe"

    print("ex02 · ¡todo correcto! ✔")


if __name__ == "__main__":
    comprobar()
