# Examen Unidad 2 · Solución de la teoría

## 1 · Observable / Observer

- **Observable**: fuente de datos que emite notificaciones cuando hay cambios.
- **Observer**: entidad suscrita al observable que reacciona a esas notificaciones.
- Notificaciones: **`on_next(valor)`**, **`on_error(error)`**, **`on_completed()`**.

## 2 · Marble diagrams

1. `-1-2-3-4-|` con `filter(impar)` → `-1---3---|`
   (se conservan 1 y 3 en su instante; el resto desaparece y completa al final).
2. `-a-b-c-|` con `take(2)` → `-a-b|` (corta justo tras el segundo valor).
3. `-a-b-X` → `on_next(a)`, `on_next(b)`, `on_error(X)`; sin `on_completed`.

## 3 · Imperativo / eventos / reactivo

- **Imperativo**: paso a paso, estado mutable, síncrono.
- **Orientado a eventos**: el programa espera eventos y lanza manejadores (callbacks).
- **Reactivo**: trata los eventos como flujos que se observan, transforman y
  combinan de forma declarativa.
- **Callback hell**: anidación creciente de callbacks difíciles de leer y
  mantener. El reactivo lo aplana con pipelines (`pipe` + operadores) y un
  único `subscribe`.

## 4 · R-R-E-M

- **Responsivo**: cumple tiempos de respuesta acordados.
- **Resiliente**: sigue respondiendo ante errores.
- **Elástico**: sigue respondiendo ante más carga.
- **Orientado a mensajes**: componentes desacoplados mediante mensajes asíncronos.

## 5 · Operadores

| Necesidad | Operador |
|---|---|
| Solo cuando deja de escribir | `debounceTime` (o `debounce`) |
| Ignorar repeticiones consecutivas | `distinct_until_changed` |
| Combinar últimos valores | `combine_latest` |
| Petición depende de la anterior | `flat_map` (o `switch_map`/`concat_map`) |
| Recuperarse de un error | `catch` |
| Reintentar 3 veces | `retry(3)` |

## 6 · Tkinter

- `command=funcion` pasa el callback **sin ejecutarlo**: Tk lo llama al pulsar.
  `command=funcion()` ejecutaría la función al construir el botón y pasaría su
  resultado (normalmente `None`).
- `partial` fija argumentos de una función: un mismo método sirve para muchos
  botones con distintos parámetros.

## 7 · GUI congelada

`mainloop()` es un bucle infinito que atiende eventos y repinta. `for msg in
consumer:` (Kafka) también es infinito: si se ejecuta dentro del hilo de la GUI,
el bucle de eventos no puede continuar y la ventana deja de responder.

Solución robusta:
1. Consumir Kafka en un **hilo aparte** (o corrutina).
2. El hilo **no toca widgets**: deposita los mensajes en una `queue.Queue`.
3. El hilo de la GUI drena la cola periódicamente con `root.after(100, drenar)`.

Tkinter no es thread-safe: actualizar widgets desde otro hilo puede funcionar en
ejemplos simples, pero provoca fallos aleatorios.
