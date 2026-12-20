# ex03 · Interfaces gráficas con Tkinter

**Temario:** Unidad 2 §3 · **Tipo:** código/GUI · **Dificultad:** ⭐⭐☆

Requisito: Tkinter (viene con Python si instalaste `tcl/tk`). Ejecuta:

```bash
python solucion.py basico        # ventana con widgets y variables enlazadas
python solucion.py grid          # distribución con grid
python solucion.py calculadora   # calculadora con functools.partial
python solucion.py tareas        # lista de tareas (Entry + Listbox + botones)
python solucion.py reloj         # actualización periódica con root.after
python solucion.py hilo          # hilo productor → cola → GUI (sin bloquear)
python solucion.py smoke         # crea y destruye cada GUI sin mostrar nada
```

Si no tienes pantalla (`$DISPLAY`), usa `smoke` o lee el código.

## Objetivos

- Estructura: `Tk()` + widgets + `mainloop()`.
- Widgets y **variables enlazadas** (`StringVar`, `BooleanVar`, `IntVar`).
- Layouts `pack` y `grid` (con `columnspan`, `sticky`, márgenes).
- `command=` como callback **sin paréntesis**.
- `functools.partial` para reutilizar un callback con distintos argumentos.
- `root.after` para tareas periódicas y para comunicar hilos con la GUI.

## 3.1 · Básico

Ventana con `Label`, `Entry`, `Combobox`, `Checkbutton` y `Button`. Al pulsar,
un `Label` muestra el texto, la opción y si se aceptó.

Pregunta: ¿por qué `command=mostrar_texto` y no `command=mostrar_texto()`?

## 3.2 · Grid

Divide la ventana en una cuadrícula: `0,0` título grande; `1,0` entrada;
`1,1` botón; `2,0` combo; `3,0` check. Usa `columnspan` y `sticky="ew"`.

## 3.3 · Calculadora

- Botones numéricos y de operación generados con un bucle.
- Cada botón usa `partial(self.pulsar, simbolo)`.
- `=` evalúa la expresión del `Entry`; error → `"Error"`.
- Con `=` final y botones de distinto tamaño (`columnspan`).

> `eval` se usa aquí solo con fines didácticos: nunca con entradas no confiables.

## 3.4 · Lista de tareas

- `Entry` + botón **Añadir** (o tecla `Enter`) → añade a un `Listbox`.
- Botón **Eliminar** → borra la selección.
- Contador con `IntVar` actualizado automáticamente.

## 3.5 · Reloj

`Label` con la hora actualizada cada segundo con `root.after(1000, actualizar)`.
Pregunta: ¿por qué no usar `while True: ... sleep(1)` dentro de la GUI?

## 3.6 · Hilo → cola → GUI

Un hilo productor genera mensajes y los mete en una `queue.Queue`; el hilo de la
GUI los consume con `root.after` y actualiza un `Text`. Es el patrón robusto
(Tkinter **no** es thread-safe) que conecta con la Unidad 3.

Preguntas:
1. ¿Qué pasaría si el hilo productor actualizara el widget directamente?
2. ¿Por qué no hacer `queue.get()` bloqueante dentro de `after`?
3. ¿Qué hace `after` exactamente?
