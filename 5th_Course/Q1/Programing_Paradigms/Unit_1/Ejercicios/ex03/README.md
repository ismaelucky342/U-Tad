# ex03 · Callbacks y desacoplamiento

**Temario:** Unidad 1 §6.3 · **Tipo:** código · **Dificultad:** ⭐⭐⭐

Completa [`solucion.py`](solucion.py) y ejecútalo:

```bash
python solucion.py
```

## Objetivos

- Pasar funciones **sin ejecutarlas** (sin paréntesis).
- Usar `sorted(key=…)` con criterios propios.
- Diseñar funciones genéricas con callbacks `on_success` / `on_error`.
- Fijar argumentos con `functools.partial`.

## 3.1 · Ordenación con criterio

```python
animals = ["ferret", "vole", "dog", "gecko"]
```

1. Ordena por longitud ascendente.
2. Ordena por longitud descendente **sin** usar `reverse=True`.
3. Ordena por la última letra de cada palabra.

## 3.2 · Edad de la mascota

`edad_de_mi_mascota(edad, edad_func)` recibe la edad y una función de conversión.
Crea conversiones para perro (×7), gato (×5) y pez (×12).

## 3.3 · Petición GET con callbacks (sin red)

Implementa:

```python
def make_get_request(url, on_success, on_error, http_get):
    ...
```

- `http_get` es una función **inyectada** `url -> (status_code, content)`.
  Así el ejercicio se prueba sin red (y en el examen suele pedirse así).
- Si `status_code == 200` → `on_success(content)`; si no → `on_error(f"{status_code}")`.
- La función **no** imprime nada ni trata los datos: solo orquesta.

Después usa la misma `make_get_request` para:

1. Mostrar `Título - Año: Póster` del primer resultado (content es JSON).
2. **Encadenar**: tras obtener la película, descargar el póster (segunda URL) y
   guardarlo simuladamente (imprime `poster guardado: <n> bytes`).
3. Caso de error: URL que devuelve 404 → se llama `on_error`.

## 3.4 · `partial` y despacho

- Con `functools.partial`, crea botones que imprimen `"Botón N pulsado"` sin
  escribir 5 funciones distintas.
- Implementa `crear_despachador(tabla)` que devuelva `(clave, *args) -> resultado`
  y lance `KeyError` con mensaje claro si la clave no existe.

## 3.5 · Preguntas

1. ¿Qué diferencia hay entre `outer(inner)` y `outer(inner())`?
2. ¿Qué ventaja aporta inyectar `http_get` frente a llamar directamente a `requests.get`?
3. ¿Por qué `sorted(animals, key=len)` funciona y `sorted(animals, key=len())` no?
4. ¿Qué hace `partial` que no haga una lambda? ¿Cuándo eliges cada uno?
