#!/usr/bin/env python3
"""ex03 · Solución: callbacks, sorted(key=...), partial y desacoplamiento.

Ejecuta con: python solucion.py (no necesita red ni paquetes externos).
"""

import json
from functools import partial


# ---------------------------------------------------------------------------
# 3.1 · Ordenación con criterio
# ---------------------------------------------------------------------------

ANIMALS = ["ferret", "vole", "dog", "gecko"]


def por_longitud(palabras):
    return sorted(palabras, key=len)


def reverse_len(s):
    """Truco de examen: criterio descendente sin reverse=True."""
    return -len(s)


def por_longitud_desc(palabras):
    return sorted(palabras, key=reverse_len)


def por_ultima_letra(palabras):
    return sorted(palabras, key=lambda s: s[-1])


# ---------------------------------------------------------------------------
# 3.2 · Edad de la mascota
# ---------------------------------------------------------------------------

def edad_de_mi_mascota(edad, edad_func):
    return edad_func(edad)


def edad_perro(edad): return edad * 7
def edad_gato(edad):  return edad * 5
def edad_pez(edad):   return edad * 12


# ---------------------------------------------------------------------------
# 3.3 · GET con callbacks e inyección de dependencia (sin red)
# ---------------------------------------------------------------------------

PELICULA = {
    "Search": [{
        "Title": "Interstellar",
        "Year": "2014",
        "Poster": "http://img.example/interstellar.jpg",
        "Type": "movie",
    }]
}


def http_get_falso(url):
    """Simula (status_code, content) de una petición HTTP."""
    if "omdbapi" in url:
        return 200, json.dumps(PELICULA).encode()
    if url.endswith(".jpg"):
        return 200, b"\x89PNG" + b"0" * 128       # bytes de póster simulados
    return 404, b"not found"


def make_get_request(url, on_success, on_error, http_get):
    """Hace la petición y delega el resultado; no trata datos ni imprime."""
    status_code, content = http_get(url)
    if status_code == 200:
        on_success(content)
    else:
        on_error(f"{status_code}")


def formatear_pelicula(data):
    primera = json.loads(data)["Search"][0]
    return f"{primera['Title']} - {primera['Year']}: {primera['Poster']}"


def descargar_pelicula_y_poster(titulo, on_success, on_error, http_get=http_get_falso):
    """Encadena dos peticiones: datos de la película → póster."""
    url_busqueda = f"http://www.omdbapi.com/?s={titulo}"

    def al_recibir_pelicula(data):
        pelicula = json.loads(data)["Search"][0]
        url_poster = pelicula["Poster"]

        def al_recibir_poster(bytes_poster):
            on_success(f"poster guardado: {len(bytes_poster)} bytes")

        make_get_request(url_poster, al_recibir_poster, on_error, http_get)

    make_get_request(url_busqueda, al_recibir_pelicula, on_error, http_get)


# ---------------------------------------------------------------------------
# 3.4 · partial y despachador
# ---------------------------------------------------------------------------

def mensaje_boton(n):
    return f"Botón {n} pulsado"


def botones_partial(n_botones=5):
    """Cada callback queda fijado con partial, sin lambdas ni funciones extra."""
    return [partial(mensaje_boton, n) for n in range(1, n_botones + 1)]


def crear_despachador(tabla):
    def despachar(clave, *args, **kwargs):
        if clave not in tabla:
            raise KeyError(f"Clave desconocida: {clave!r}. Disponibles: {sorted(tabla)}")
        return tabla[clave](*args, **kwargs)
    return despachar


# ---------------------------------------------------------------------------
# Comprobaciones
# ---------------------------------------------------------------------------

def comprobar():
    # 3.1
    assert por_longitud(ANIMALS) == ["dog", "vole", "gecko", "ferret"]
    assert por_longitud_desc(ANIMALS) == ["ferret", "gecko", "vole", "dog"]
    assert por_ultima_letra(["perro", "gato", "pez"]) == ["perro", "gato", "pez"]

    # 3.2
    assert edad_de_mi_mascota(4, edad_perro) == 28
    assert edad_de_mi_mascota(4, edad_gato) == 20
    assert edad_de_mi_mascota(4, edad_pez) == 48

    # 3.3 · mostrar película
    recibido = []
    errores = []
    make_get_request("http://www.omdbapi.com/?s=interstellar",
                     lambda data: recibido.append(formatear_pelicula(data)),
                     errores.append,
                     http_get_falso)
    assert recibido == ["Interstellar - 2014: http://img.example/interstellar.jpg"]
    assert errores == []

    # 3.3 · encadenar póster
    resultados = []
    descargar_pelicula_y_poster("interstellar", resultados.append, errores.append)
    assert resultados == ["poster guardado: 132 bytes"], resultados

    # 3.3 · caso de error
    make_get_request("http://imagen.example/rota.png", recibido.append, errores.append, http_get_falso)
    assert errores == ["404"]

    # 3.4
    botones = botones_partial()
    assert [b() for b in botones] == [f"Botón {n} pulsado" for n in range(1, 6)]

    d = crear_despachador({"doble": lambda x: 2 * x, "constante": lambda: 42})
    assert d("doble", 21) == 42
    assert d("constante") == 42
    try:
        d("nada")
        raise AssertionError("debía lanzar KeyError")
    except KeyError as e:
        assert "nada" in str(e)

    # alias vs llamada
    def inner(): return "inner"
    def outer(func): return f"recibí {func()}"

    assert outer(inner) == "recibí inner"          # paso de función
    assert callable(inner)                         # sigue siendo función

    print("ex03 · ¡todo correcto! ✔")


if __name__ == "__main__":
    # Demo legible además de los asserts
    print("Ordenaciones:")
    print("  por longitud       :", por_longitud(ANIMALS))
    print("  descendente (sin reverse):", por_longitud_desc(ANIMALS))
    print("  por última letra   :", por_ultima_letra(ANIMALS))

    comprobar()
