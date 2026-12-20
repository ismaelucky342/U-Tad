#!/usr/bin/env python3
"""Examen Unidad 1 · Solución práctica.

Ejecuta con: python solucion.py
"""

import json
from functools import reduce


# ---------------------------------------------------------------------------
# P1 · Pipeline funcional
# ---------------------------------------------------------------------------

def normalizar_y_filtrar(palabras):
    """strip + lower + sin duplicados + longitud desc (sin reverse) + alfabético."""
    normalizadas = map(lambda s: s.strip().lower(), palabras)
    return sorted(set(normalizadas), key=lambda s: (-len(s), s))


# ---------------------------------------------------------------------------
# P2 · Closure validadora
# ---------------------------------------------------------------------------

def crear_validador(criterio, mensaje):
    def validar(valor):
        if not isinstance(valor, str):
            raise TypeError(f"Se esperaba str, llegó {type(valor).__name__}")
        if criterio(valor):
            return True, ""
        return False, mensaje
    return validar


longitud_minima = crear_validador(lambda s: len(s) >= 3, "Debe tener al menos 3 caracteres")
empieza_mayuscula = crear_validador(lambda s: s[:1].isupper(), "Debe empezar por mayúscula")


# ---------------------------------------------------------------------------
# P3 · Petición JSON con callbacks (sin red)
# ---------------------------------------------------------------------------

CATALOGO = {
    "http://pelis.example/api?t=interstellar": {
        "Titulo": "Interstellar", "Year": "2014",
        "Poster": "http://img.example/poster.jpg",
    },
    "http://img.example/poster.jpg": b"\x89PNG" + b"x" * 64,
}


def http_get_falso(url):
    if url not in CATALOGO:
        return 404, b""
    dato = CATALOGO[url]
    if isinstance(dato, bytes):
        return 200, dato
    return 200, json.dumps(dato).encode()


def pedir_json(url, on_success, on_error, http_get):
    status, content = http_get(url)
    if status == 200:
        on_success(json.loads(content))
    else:
        on_error(f"HTTP {status}")


def pedir_bytes(url, on_success, on_error, http_get):
    """Variante para recursos binarios (p. ej. el póster): no parsea JSON."""
    status, content = http_get(url)
    if status == 200:
        on_success(content)
    else:
        on_error(f"HTTP {status}")


def mostrar_pelicula_y_poster(titulo, on_success, on_error, http_get=http_get_falso):
    url = f"http://pelis.example/api?t={titulo}"

    def al_recibir_pelicula(datos):
        url_poster = datos["Poster"]

        def al_recibir_poster(bytes_poster):
            on_success(f"{datos['Titulo']} ({datos['Year']}) - póster {len(bytes_poster)} bytes")

        pedir_bytes(url_poster, al_recibir_poster, on_error, http_get)

    pedir_json(url, al_recibir_pelicula, on_error, http_get)


# ---------------------------------------------------------------------------
# P4 · reduce en una pasada
# ---------------------------------------------------------------------------

def estadisticas(numeros):
    acc = reduce(
        lambda a, x: {
            "n": a["n"] + 1,
            "suma": a["suma"] + x,
            "min": x if a["min"] is None or x < a["min"] else a["min"],
            "max": x if a["max"] is None or x > a["max"] else a["max"],
        },
        numeros,
        {"n": 0, "suma": 0, "min": None, "max": None},
    )
    if acc["n"] == 0:
        return {"n": 0}
    acc["media"] = acc["suma"] / acc["n"]
    return acc


# ---------------------------------------------------------------------------
# P5 · Caza el bug
# ---------------------------------------------------------------------------

def anadir(pedido, lista=None):
    if lista is None:          # ¡lista nueva en cada llamada!
        lista = []
    lista.append(pedido)
    return lista


# ---------------------------------------------------------------------------
# Comprobaciones
# ---------------------------------------------------------------------------

def comprobar():
    # P1
    assert normalizar_y_filtrar([" Hola", "mundo", "HOLA ", "python"]) == ["python", "mundo", "hola"]
    assert normalizar_y_filtrar([]) == []
    assert normalizar_y_filtrar(["ab", "cd", "AB"]) == ["ab", "cd"]

    # P2
    assert longitud_minima("abc") == (True, "")
    assert longitud_minima("ab") == (False, "Debe tener al menos 3 caracteres")
    assert empieza_mayuscula("Hola") == (True, "")
    assert empieza_mayuscula("hola") == (False, "Debe empezar por mayúscula")
    try:
        longitud_minima(123)
        raise AssertionError("debía lanzar TypeError")
    except TypeError:
        pass

    # P3
    ok, err = [], []
    mostrar_pelicula_y_poster("interstellar", ok.append, err.append)
    assert ok == ["Interstellar (2014) - póster 68 bytes"], ok
    assert err == []

    mostrar_pelicula_y_poster("no_existe", ok.append, err.append)
    assert err == ["HTTP 404"]

    # P4
    assert estadisticas([1, 2, 3, 4]) == {"n": 4, "suma": 10, "media": 2.5, "min": 1, "max": 4}
    assert estadisticas([]) == {"n": 0}
    assert estadisticas([-5]) == {"n": 1, "suma": -5, "media": -5, "min": -5, "max": -5}

    # P5
    assert anadir("x") == ["x"]
    assert anadir("y") == ["y"]          # sin arrastrar "x"
    a = [1, 2]
    b = a
    b.append(3)
    assert a == [1, 2, 3]                # aliasing: mismo objeto
    c = a[:]
    c.append(4)
    assert a == [1, 2, 3]                # la copia sí es independiente

    print("examen Unidad 1 · ¡todo correcto! ✔")


if __name__ == "__main__":
    comprobar()
