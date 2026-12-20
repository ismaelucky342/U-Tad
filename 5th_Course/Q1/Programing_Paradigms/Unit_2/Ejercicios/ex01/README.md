# ex01 · RxPY básico

**Temario:** Unidad 2 §2.1–§2.2 · **Tipo:** código · **Dificultad:** ⭐⭐☆

Requisito: `pip install rx` (RxPY 3). Si no está instalado, el script lo indica
y termina sin error.

Completa [`solucion.py`](solucion.py) y ejecútalo:

```bash
python solucion.py
```

## Objetivos

- Crear observables con `create`, `of`, `from_` y `range`.
- Entender `on_next`, `on_error` y `on_completed`.
- Suscribir observers con lambdas y con clase (`Observer`).
- Usar `pipe` sin modificar el observable original.

## 1.1 · `create`

Implementa `observable_hola()` que, al suscribirse, emita `"Hola"`, `"Adiós"` y complete.

## 1.2 · Factorías

1. `of(1, 2, 3)` → recoge `[1, 2, 3]`.
2. `from_([10, 20, 30])` → recoge `[10, 20, 30]`.
3. `range(1, 4)` → recoge `[1, 2, 3]` (ojo: el segundo argumento no está incluido).

## 1.3 · Observer como clase

Implementa `Recolector(Observer)` que guarde en listas los valores, el error y si completó.
Suscríbete con él a un observable que emite y a otro que falla.

## 1.4 · Teclado simulado

Crea `observable_teclado(mensajes)` que lea de una lista (simula `input`):
emite cada mensaje y completa cuando la lista se agota. **No** uses `input` real:
el ejercicio debe poder ejecutarse sin teclado.

## 1.5 · Pipe

Con `of("Hola", "Adiós")`:

1. Crea un pipe que ponga en mayúscula y añada el prefijo `"Recibido: "`.
2. Suscríbete al pipe y al original: el original **no** cambia.
3. Hazlo también en una sola línea encadenada.

## 1.6 · Errores

Crea un observable que emita `1`, `2` y llame a `on_error("boom")`.
Comprueba que el observer recibe el error y que **no** se llama a `on_completed`.

## 1.7 · Mini reto

De `range(10)`: quédate con los pares, elévalos al cuadrado, coge los 3 primeros.
Resultado esperado: `[0, 4, 16]`.
