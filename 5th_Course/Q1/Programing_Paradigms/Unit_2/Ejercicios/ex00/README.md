# ex00 · Del imperativo al reactivo

**Temario:** Unidad 2 §1 · **Tipo:** teoría · **Dificultad:** ⭐⭐☆

## Objetivos

- Diferenciar **imperativo**, **orientado a eventos** y **reactivo**.
- Identificar **Observable**, **Observer** y **operador** en un sistema real.
- Leer e interpretar **marble diagrams**.
- Detectar *callback hell* y saber cuándo **no** usar reactivo.

> Responde en papel y contrasta con [`solucion.md`](solucion.md).

## Notación de marble diagrams

```
-  tiempo (un frame)
a  valor emitido
|  on_completed (fin correcto)
X  on_error
```

Ejemplo: `-a-b-c-|` = emite `a`, luego `b`, luego `c`, y termina.

## 0.1 · Clasifica cada escenario

Indica si el enfoque descrito es **imperativo**, **orientado a eventos** o
**reactivo** y justifica en una frase:

1. `while True: if hay_dato(): procesar(leer())`
2. `boton.configure(command=al_pulsar)`
3. `flujo.pipe(filter(valido), map(formatear)).subscribe(pintar)`
4. `for linea in fichero: total += int(linea)`
5. Una cola de mensajes que notifica a sus suscriptores cada vez que llega uno.
6. `root.mainloop()`.

## 0.2 · Anatomía de una app reactiva

En una app de chat con Tkinter:
`KafkaConsumer → observable → operadores → TextUpdater → widget Text`.

1. ¿Quién es el **Observable**?
2. ¿Quién es el **Observer**?
3. ¿Dónde hay un **operador**?
4. ¿Quién llama a `on_next` y quién lo implementa?
5. ¿Qué representa `on_completed`?

## 0.3 · Marble diagrams

Predice la salida (secuencia y operador aplicado):

1. `-1-2-3-|` con `map(x -> x * 2)`
2. `-1-2-3-4-|` con `filter(x -> x % 2 == 0)`
3. `-a-b-c-|` con `take(2)`
4. `merge(-a--b--|, --c--d-|)`
5. `zip(-1--2--3--|, -a--b--c--|)` → ¿pares emitidos?
6. `-1--2------3-|` con `debounceTime(2)`: ¿qué valores se descartan?
7. `-a-b-X` → ¿qué recibe el observer?

## 0.4 · Callback hell

Este pseudocódigo anida callbacks. Reescríbelo como un pipeline reactivo
(observable + operadores + observer) explicando qué hace cada paso:

```python
peticion(url_pelis, on_ok=lambda datos:
    peticion(datos["poster"], on_ok=lambda img:
        peticion(img["url"], on_ok=lambda final:
            print(final)))))
```

## 0.5 · R-R-E-M

Relaciona cada propiedad (Responsivo, Resiliente, Elástico, Orientado a
mensajes) con una decisión de diseño:

1. Usar un broker de mensajes entre módulos.
2. Añadir réplicas de un servicio cuando sube la carga.
3. Tener un timeout y un plan de recuperación ante caídas.
4. Definir un SLA de 200 ms para la UI.

## 0.6 · Polling vs push

1. ¿Por qué el bucle de sondeo gasta CPU aunque no haya datos?
2. ¿Qué hace el patrón Observer con la CPU mientras no hay datos?
3. ¿Quién inicia el intercambio en cada modelo (cliente o productor)?

## 0.7 · ¿Cuándo NO usar reactivo?

Marca y justifica: un script que procesa 3 ficheros de una vez al día, una UI
con estado complejo, un cálculo matemático puntual, un servicio con miles de
eventos por segundo.
