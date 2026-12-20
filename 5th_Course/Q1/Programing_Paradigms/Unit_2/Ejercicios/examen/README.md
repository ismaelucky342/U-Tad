# Examen · Unidad 2

**Duración sugerida:** 90 minutos · **Puntuación total:** 10 puntos

- Teoría → [`solucion.md`](solucion.md)
- Práctica → implementa en un `.py` y compara con [`solucion.py`](solucion.py)

---

## Parte I · Teoría (3 puntos · 0,5 por pregunta)

1. Define **Observable**, **Observer** y nombra las tres notificaciones que
   recibe un observer.
2. Marble diagrams:
   - `-1-2-3-4-|` con `filter(impar)` → ¿salida?
   - `-a-b-c-|` con `take(2)` → ¿salida?
   - `-a-b-X` → ¿qué recibe el observer?
3. Diferencia **imperativo**, **orientado a eventos** y **reactivo**. ¿Qué es el
   *callback hell* y cómo lo reduce el reactivo?
4. R-R-E-M: define las cuatro propiedades.
5. Di qué operador usarías para:
   - "solo cuando el usuario deja de escribir"
   - "ignorar repeticiones consecutivas"
   - "combinar el último valor de dos flujos"
   - "hacer una petición que depende de la anterior"
   - "recuperarse de un error"
   - "reintentar 3 veces"
6. Tkinter: ¿por qué `command=funcion` y no `command=funcion()`? ¿Para qué sirve
   `functools.partial`?
7. La GUI se congela al consumir Kafka dentro del hilo de `mainloop`. Explica por
   qué y da la solución robusta (hilo + cola + `after`).

## Parte II · Práctica (7 puntos)

### P1 · Pipeline Rx (1,5 pts)

Con la lista local `PELICULAS` (diccionarios con `Title`, `Type`, `Year`,
`imdbID`): filtra `Type == "movie"`, formatea `(imdbID) - Title (Year)` y recoge
el resultado con `to_list`. Comprueba la lista exacta.

### P2 · Errores (2 pts)

1. Un observable "flaky" falla las 2 primeras suscripciones y a la 3.ª emite
   `"ok"` y completa. Usa `retry(3)` y comprueba que hubo 3 intentos.
2. Un observable lanza una excepción en `map`; recupérala con `catch` y emite
   `"recuperado"`.

### P3 · GUI con partial (2 pts)

Ventana con:
- un `Label` de resultado,
- tres botones `N1`, `N2`, `N3` creados con `partial` que muestren
  `"Botón Nx pulsado"` en el `Label`,
- un `Entry` y un botón que copien su texto al `Label`.

Incluye un modo `smoke` que cree la GUI, procese eventos y la destruya.

### P4 · Combinación de flujos (1,5 pts)

Con dos `Subject` (`temperatura`, `humedad`), usa `combine_latest` para emitir
`f"{temp}ºC {hum}%"` cada vez que cambie cualquiera. Comprueba la secuencia de
salida para:
`temp=20, hum=40, temp=22, hum=45, temp=21`.

### P5 · Caza el bug (1 pt)

```python
from rx import of
of(1, 2, 3).subscribe(print())
resultado = of(1, 2, 3).pipe(ops.map(lambda x: x * 10))
print(resultado)
```

1. ¿Qué falla en la primera línea?
2. ¿Por qué la segunda imprime un Observable y no `[10, 20, 30]`?
3. Corrige ambas.
