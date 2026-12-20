# Tema 2 · Programación reactiva y aplicaciones con GUI

> Asignatura PAPR · Python · Librerías: `rx` (ReactiveX / RxPY), `tkinter`, `kafka-python`

---

## 1. Del paradigma imperativo al reactivo

### 1.1 Imperativo: ventajas y límites
- Describe el algoritmo **paso a paso** (estado + instrucciones síncronas). Intuitivo y eficiente en tareas deterministas.
- **Límite**: es *bloqueante*. Ejemplo:
  ```python
  num1 = input("primer número: ")   # el programa se detiene aquí
  num2 = input("segundo número: ")  # y aquí
  print(num1 + num2)
  ```
  En una app con GUI esto congela la interfaz (mala experiencia). Con varias fuentes asíncronas (usuario, BD, ficheros, APIs, hardware) el flujo lineal se rompe y hay que recurrir a interrupciones, callbacks o hilos → mucha complejidad y errores.

### 1.2 Orientado a eventos: paso intermedio
- El sistema no ejecuta linealmente: **espera eventos** (clic, mensaje, lectura de sensor) y cada uno dispara un **manejador**.
- Común en GUIs (Java Swing, .NET, JS en navegador) y servicios web (Node.js). Más natural para lo asíncrono.
- **Desventaja**: al crecer eventos y callbacks anidados aparece el **callback hell** (código ilegible y difícil de mantener).

### 1.3 Reactivo: la evolución
- Los eventos pasan a ser **flujos continuos de datos (streams)** que se **observan, transforman y combinan de forma declarativa**. El código se centra en *qué hacer con los datos*, no en cómo gestionar la asincronía (lo hace la infraestructura, p. ej. RxPY).
- Surge por sistemas distribuidos, cloud y gestión de millones de interacciones en tiempo real.

| Paradigma | Ejemplo con archivos |
|---|---|
| Imperativo | "Lee este archivo, procesa sus datos, guarda el resultado." |
| Orientado a eventos | "Cuando llegue un archivo nuevo, ejecuta la función de procesamiento." |
| **Reactivo** | "Considera los archivos como un flujo; cada vez que aparezca uno, aplícale automáticamente la transformación y guárdalo." |

- El software reactivo reacciona a cambios, usa **operaciones asíncronas** (el código sigue ejecutándose) y gestiona resultados/errores con **callbacks**:
  ```
  num1 = leerValor("introduce un número: ")
  num1.ready = (v) => { operar(num1) }     // pseudocódigo: continúa y reacciona cuando haya dato
  ```
- Los flujos llegan **a distintos ritmos**: hay que sincronizarlos.
- Se basa en el patrón **Observer** (ver Tema 1): los módulos son notificados en vez de consultar continuamente.

---

## 2. ReactiveX en Python (RxPY)

API de programación reactiva con flujos observables. Existe para muchos lenguajes: RxJava, RxJS, Rx.NET, UniRx (Unity), RxScala, RxClojure, RxCpp, Rx.rb, RxGroovy, RxJRuby, RxKotlin…

```bash
pip install rx        # (en un entorno virtual)
```

### 2.1 Repaso: lambdas
Funciones anónimas: solo **una expresión**, sin variables locales ni sentencias. La programación reactiva las usa mucho porque los operadores reciben funciones.
```python
x = lambda a: a + 10
print(x(5))   # 15
```

### 2.2 Conceptos básicos

| Concepto | Descripción |
|---|---|
| **Observable** | Objeto que va obteniendo datos y **emite notificaciones** cuando hay cambios (p. ej. lee del teclado). |
| **Observer** | Entidad **suscrita** al observable que **actúa** cuando recibe una notificación. |

Notificaciones que recibe un observer: `on_next(valor)` (nuevo dato) · `on_error(e)` (error) · `on_completed()` (fin del flujo).

#### Crear un observable con `create`
```python
from rx import create

def generador(observer, scheduler):     # recibe siempre observer y scheduler
    observer.on_next('Hola')
    observer.on_next('Adiós')
    observer.on_completed()

observable = create(generador)

observable.subscribe(
    on_next=lambda v: print(f'Recibido: {v}'),
    on_completed=lambda: print('El observable ha finalizado'),
)
```
- `create(f)`: crea un observable; `f` se ejecuta al suscribirse.
- `observer.on_next(x)` emite un dato a todos los observers suscritos; `on_completed()` indica que terminó.
- `observable.subscribe(...)` añade un observer.

#### Observer como clase (buena práctica)
```python
from rx.core import Observer

class Printer(Observer):
    def on_next(self, v):
        print(v)
    def on_completed(self):
        print("El observable ha finalizado")
    def on_error(self, e):
        print(f"Error: {e}")

observable.subscribe(Printer())
```

#### Factorías de observables
```python
from rx import of, from_

of('Hola', 'Adiós').subscribe(lambda v: print(f'Recibido: {v}'))  # de valores sueltos
                                                                  # (si solo pasas una función, se suscribe a on_next)
from_([1, 2, 3, 4, 5]).subscribe(                                 # de un iterable
    on_next=lambda v: print(f'Recibido: {v}'),
    on_completed=lambda: print('Terminado'),
    on_error=lambda e: print(f'Error: {e}')
)
```

#### Ejemplo: observable que lee del teclado
```python
from rx import create
from rx.core import Observer

class Printer(Observer):
    def on_next(self, v):
        print(v)

def observer_teclado(observer, scheduler):
    while True:
        msg = input('Introduce un mensaje')
        if msg:
            observer.on_next(msg)
        else:
            observer.on_completed()
            return

create(observer_teclado).subscribe(Printer())
```
(No es realmente asíncrono, pero ilustra el funcionamiento.)

### 2.3 Pipes, operadores y *chaining*
Pregunta: ¿hay que adaptar todo el software al formato que emite el observable? **No**: un **pipe** permite modificar los datos entre observable y observer (análogo a los pipes de SO: comunican dos procesos transformando el mensaje). Dentro del pipe se encadenan **operadores**.

```python
from rx import of, operators

observable = of('Hola', 'Adiós')

observable_pipe = observable.pipe(
    operators.map(lambda s: s.upper()),
    operators.map(lambda s: f'En mayúscula: {s}')
)

observable_pipe.subscribe(lambda v: print(f'Recibido: {v}'))
# Recibido: En mayúscula: HOLA
# Recibido: En mayúscula: ADIÓS
```
- `pipe()` devuelve **otro observable**: se encadenan parejas observable-observer.
- Suscribirse al **observable original** da los datos **sin modificar**; se pueden tener varios observers (uno al original y otro al pipe) y disponer de los datos en todos sus formatos.
- Se puede escribir en una línea: `of(...).pipe(...).subscribe(...)`.

### 2.4 Operadores de ReactiveX

**Combinación**
| Operador | Función |
|---|---|
| `combineLatest` | Combina los valores más recientes de cada observable cuando cualquiera emite. |
| `concat` | Emite todos los valores de un observable y, al completar, los del siguiente. |
| `merge` | Mezcla emisiones de varios observables según llegan. |
| `race` | Solo deja pasar el observable que emite primero. |
| `startWith` | Inserta valores iniciales antes del flujo original. |
| `withLatestFrom` | Cada vez que emite la fuente, obtiene también el último valor de otros observables. |
| `zip` | Agrupa emisiones por índice (1.º de cada flujo, luego 2.º…). |

**Filtrado**
| Operador | Función |
|---|---|
| `debounceTime` | Emite solo si pasa un tiempo sin nuevas emisiones (efecto rebote). |
| `debounce` | Como el anterior, pero un observable define cuándo emitir. |
| `distinct` | Emite solo cuando el valor cambia respecto al anterior (evita repeticiones). |
| Otros | `filter, find, first, take, single, takeUntil, takeWhile, auditTime, throttleTime, sampleTime, windowToggle` |

**Otros operadores comunes**
- *Creación*: `of, from, fromPromise, interval, timer, defer, range, iif, never, empty`
- *Errores*: `throwError, catch, retry, retryWhen, onErrorResumeNext`
- *Transformación*: `map, pluck, buffer, mergeMap, switchMap, exhaustMap, concatMap, expand, toArray, windowWhen`
- *Multicasting*: `share, shareReplay`
- *Utilidad*: `tap, finalize, timeInterval, defaultIfEmpty, delay, delayWhen, dematerialize, repeat, timeout`

### 2.5 Marble Diagrams
Documentación visual de cada operador (https://rxmarbles.com/). Tienen 3 partes:
1. **Línea de tiempo de entrada** (datos que llegan; inicio y fin).
2. **Transformación** (operador/función aplicada).
3. **Línea de tiempo de salida**.

Normalmente hay una entrada y una salida, pero puede haber varias. La **flecha final** indica si el flujo termina con **éxito** o con **error**. Ejemplo: `map(x → x·10)`.

### 2.6 Ejercicio: buscador de películas (OMDB) con ReactiveX
**Enunciado**: descargar **todas** las páginas de resultados de un título (la API pagina de 10 en 10: `&page=N`; p. ej. 44 resultados → 5 páginas; el JSON incluye `totalResults`). Imprimir solo los de `Type == "movie"` con formato `(ID) – TÍTULO: URL_POSTER (AÑO)`.

**Diseño reactivo**
- **Observable**: hace las peticiones y emite uno a uno los resultados de cada página (`on_next`), pasa a la siguiente página mientras queden.
- **Pipe**: `filter` (solo `movie`) + `map` (formato).
- **Observer**: imprime.

```python
import math, json
from requests import get
from rx import create, operators
from rx.core import Observer

class MoviesObserver(Observer):
    def on_next(self, value):    print(f"{value}")
    def on_error(self, error):   print(f"Error: {error}")
    def on_completed(self):      print("Finished!")

def make_get_request(url, on_success, on_error):
    response = get(url)
    if response.status_code == 200:
        on_success(response.content)
    else:
        on_error(response.status_code)

def get_movies(observer, scheduler):
    title = "interstellar"
    page = 1
    url_omdb = f"http://www.omdbapi.com/?apikey=<API_KEY>&s={title}&page={page}"

    def display_error_msg(error_code):
        observer.on_error(error_code)

    def on_page(data):                       # (en el original también se llama get_movies)
        nonlocal page
        data_json = json.loads(data)
        num_pages = math.ceil(int(data_json["totalResults"]) / 10.0)
        for movie in data_json["Search"]:
            observer.on_next(movie)          # emite cada película
        if page < num_pages:
            page += 1
            url = f"http://www.omdbapi.com/?apikey=<API_KEY>&s={title}&page={page}"
            make_get_request(url, on_page, display_error_msg)

    make_get_request(url_omdb, on_page, display_error_msg)
    observer.on_completed()

observable = create(get_movies)
observable_filtered = observable.pipe(
    operators.filter(lambda m: m["Type"] == "movie"),
    operators.map(lambda m: f'({m["imdbID"]}) - {m["Title"]}: {m["Poster"]} ({m["Year"]})')
)
observable_filtered.subscribe(MoviesObserver())
# (tt0816692) - Interstellar: https://...jpg (2014)
# (tt4415360) - The Science of Interstellar: ... (2014) ...
```
**Idea clave**: la salida no aparece de golpe sino **secuencialmente**: obtener un dato nuevo es un *cambio que se notifica* y el programa reacciona imprimiéndolo. Anidar las funciones no es lo más escalable, pero ayuda a entender el concepto. Puede haber varios flujos y la interfaz no tiene por qué ser una terminal → hará falta trabajo asíncrono (Tema 3).

---

## 3. Interfaces gráficas con Tkinter

Tkinter es la librería **estándar** de Python para GUIs (en Windows, instalar Python con `tcl/tk`). Se basa en colocar **widgets** en una ventana → enfoque **declarativo**: indicas qué widget y dónde; la librería lo dibuja.

### 3.1 Estructura básica
```python
import tkinter as tk

root = tk.Tk()                  # ventana principal
root.title("Hola Tkinter")      # título
root.geometry("300x150")        # "ANCHOxALTO" (string)
root.mainloop()                 # bucle principal de la GUI
```
`mainloop()` es un **bucle infinito** que detecta y procesa cambios (pulsaciones, movimiento de ventana, actualizar textos…) y repinta.

### 3.2 Widgets principales
`Label, Button, Entry, Combobox (ttk), Checkbutton, Radiobutton, Menu…`

```python
import tkinter as tk
from tkinter import ttk            # Combobox está en ttk

def mostrar_texto():
    texto = entry.get()
    seleccionado = combo.get()
    aceptado = "Sí" if check_var.get() else "No"
    hello.config(text=f"{texto} | {seleccionado} | Acepta: {aceptado}")

root = tk.Tk()
root.title("Hola Tkinter")
root.geometry("300x250")

hello = tk.Label(text='Hola!');                  hello.pack(pady=5)
entry = tk.Entry(root);                          entry.pack(pady=5)

combo = ttk.Combobox(root, values=["Opción 1", "Opción 2", "Opción 3"])
combo.current(0)                                 # valor por defecto
combo.pack(pady=5)

check_var = tk.BooleanVar(value=False)           # variable enlazada al widget
check = tk.Checkbutton(root, text="Aceptar términos", variable=check_var)
check.pack(pady=5)

btn = tk.Button(root, text="Mostrar", command=mostrar_texto)   # command = callback (sin paréntesis)
btn.pack(pady=5)

root.mainloop()
```
- `Entry.get()` / `Combobox.get()` leen el valor; `Label.config(text=...)` lo modifica.
- **Variables enlazadas** (`BooleanVar`, `StringVar`…): al cambiar el widget cambia la variable y viceversa; se lee con `.get()` (y se escribe con `.set()`).
- `command=` es un **callback**: se pasa la función **sin ejecutarla**.

### 3.3 Distribución (layout)
- `.pack()`: coloca los widgets automáticamente en el orden en que se añaden (`pady`/`padx` = márgenes).
- `.grid(row=, column=, columnspan=, ipadx=, ipady=, padx=, pady=, sticky=)`: divide la ventana en una cuadrícula; permite ocupar varias celdas (`columnspan`).
```python
from tkinter import Tk, Label, Button, Entry, BooleanVar, Checkbutton
from tkinter.ttk import Combobox

class GUITest:
    def __init__(self):
        self.root = Tk()
        self.root.title("TKinter Grid")
        self.root.geometry("500x200")

        Label(text='Hola!', font=('Arial Bold', 50)).grid(column=0, row=0)
        Label(text='Esto sale más pequeño', font=('Arial', 24)).grid(column=1, row=0)
        Button(text='Pulsa', command=self.onButtonClick).grid(column=1, row=1)

        self.entry = Entry(bg='#eeeeee', fg='#111111')
        self.entry.grid(column=0, row=2)

        self.combo = Combobox(values=['Cero','Uno','Dos','Tres','Cuatro'], state='readonly')
        self.combo.grid(column=0, row=3)
        self.combo.current(2)

        self.checkState = BooleanVar(value=True)
        Checkbutton(text='Sí o No', var=self.checkState).grid(column=0, row=4)

        self.root.mainloop()

    def onButtonClick(self):
        print("Button Clicked!")

GUITest()
```

### 3.4 `functools.partial` (funciones parciales)
Problema: `command=` espera una función **sin argumentos**, pero queremos que cada botón haga algo distinto (sin crear una función por botón). `partial` crea una nueva función a partir de otra **fijando algunos argumentos**.
```python
from functools import partial

def f(a, b, c, x):
    return 1000*a + 100*b + 10*c + x
g = partial(f, 3, 1, 4)        # fija a, b, c
print(g(5))                    # 3145

def add(a, b, c):
    return 100*a + 10*b + c
add_part = partial(add, c=2, b=1)   # fijar por nombre si no se respeta el orden
print(add_part(3))             # 312
```
Para saber qué botón se pulsó se pueden usar **lambdas o funciones parciales**.

### 3.5 Ejercicio: calculadora
Botones numéricos y de operación; al pulsar se escribe el símbolo en el panel superior; con `=` se muestra el resultado.
```python
import tkinter as tk
import tkinter.font
from functools import partial

class Calculadora:
    def __init__(self):
        self.symbols = ["7","8","9","+","4","5","6","-","1","2","3","*","0","/","="]
        self.root = tk.Tk()
        self.root.title("Calculadora")
        self.root.geometry("250x330")
        helv36 = tk.font.Font(family='Helvetica', size=10, weight=tk.font.BOLD)

        self.operationVar = tk.StringVar()
        self.operation = tk.Entry(self.root, font=helv36, textvariable=self.operationVar)
        self.operation.grid(row=0, column=0, columnspan=4, ipadx=50, ipady=10, pady=2)

        current_row, current_col = 1, 0
        for symbol in self.symbols:
            button = tk.Button(self.root, text=symbol, font=helv36,
                               command=partial(self.button_pressed, symbol))   # partial fija el símbolo
            if symbol == "=":
                button.grid(row=current_row, column=current_col, columnspan=2,
                            ipadx=50, ipady=20, padx=1, pady=1)
            else:
                button.grid(row=current_row, column=current_col,
                            ipadx=20, ipady=20, padx=1, pady=1)
            current_col = (current_col + 1) % 4          # siguiente columna; salto de fila al llegar a 4
            if current_col == 0:
                current_row += 1
        self.root.mainloop()

    def button_pressed(self, button_sym):
        try:
            if button_sym == "=":
                self.operationVar.set(eval(self.operationVar.get()))
            else:
                self.operationVar.set(self.operationVar.get() + button_sym)
        except:
            self.operationVar.set("Error")

calc = Calculadora()
```
> `eval` es cómodo aquí, pero evalúa código arbitrario: no usarlo con entradas no confiables.

---

## 4. Integración Tkinter + ReactiveX (con Kafka)

### 4.1 Apache Kafka (resumen)
Plataforma **distribuida de streaming de eventos**: publicar, almacenar, procesar y **suscribirse** a flujos de datos de varias fuentes y enviarlos a distintos consumidores. Se usa mucho para conectar **microservicios**. Funciona con **topics**: cada cliente escribe/lee del topic indicando su nombre; todos los que escuchan reciben cada mensaje.

**Instalación en Windows vía WSL2 (Ubuntu)**
```bash
wsl --install                           # PowerShell como administrador (instala Ubuntu; configurar usuario y reiniciar)
sudo apt update
sudo apt install default-jre            # Java
wget https://dlcdn.apache.org/kafka/4.1.0/kafka_2.13-4.1.0.tgz
tar -xzf kafka_2.13-4.1.0.tgz && cd kafka_2.13-4.1.0

# Terminal 1: arrancar el bróker
KAFKA_CLUSTER_ID="$(bin/kafka-storage.sh random-uuid)"
bin/kafka-storage.sh format --standalone -t $KAFKA_CLUSTER_ID -c config/server.properties
bin/kafka-server-start.sh config/server.properties

# Terminal 2: crear topic
bin/kafka-topics.sh --create --topic paradigmasdeprogramacion --bootstrap-server localhost:9092
# Terminal 3: consumidor de consola
bin/kafka-console-consumer.sh --topic paradigmasdeprogramacion --from-beginning --bootstrap-server localhost:9092
# Terminal 4: productor de consola (lo que escribas llega al consumidor)
bin/kafka-console-producer.sh --topic paradigmasdeprogramacion --bootstrap-server localhost:9092
```

**Consumidor en Python** (`pip install kafka-python`, en un venv)
```python
from kafka import KafkaConsumer

consumer = KafkaConsumer(
    "paradigmasdeprogramacion",
    bootstrap_servers='localhost:9092',
    auto_offset_reset='latest'          # solo mensajes nuevos
)
for msg in consumer:
    print(msg.value.decode("utf-8"))
```

### 4.2 Ejercicio: GUI reactiva que lee de Kafka
**Enunciado**: ventana con un `Entry` (topic), un `Button` y un `Text` (texto multilínea de tamaño variable). Al pulsar, conectar al bróker y, a medida que llegan mensajes, **emitirlos con ReactiveX** a la GUI, que los muestra en orden en el `Text`.

**Arquitectura**
- *Observable*: `KafkaListenerReact.observable_kafka` (emite cada mensaje recibido).
- *Observer*: `TextUpdater` (inserta cada mensaje en el widget `Text`).
- *GUI*: `KafkaGUI` (crea widgets y conecta observable-observer al pulsar).

```python
import tkinter as tk
from rx import create
from rx.core import Observer
from kafka import KafkaConsumer

class KafkaGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Kafka UI")
        self.root.geometry("400x300")

        self.entry = tk.Entry(self.root, width=25)
        self.entry.grid(row=0, column=0, padx=5, pady=10, sticky="ew")

        self.button = tk.Button(self.root, text="Iniciar", command=self.on_button_click)
        self.button.grid(row=0, column=1, padx=5, pady=10)

        self.text_box = tk.Text(self.root, height=10, width=50)
        self.text_box.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

        self.root.mainloop()

    def on_button_click(self):
        topic = self.entry.get()
        kafka_listener = KafkaListenerReact(topic)
        observable = create(kafka_listener.observable_kafka)
        observable.subscribe(TextUpdater(self.text_box))

class TextUpdater(Observer):
    def __init__(self, text_box):
        self.text_box = text_box
    def on_next(self, value):
        self.text_box.insert(tk.END, f"msg: {value}\n")
    def on_error(self, error):
        self.text_box.insert(tk.END, f"Error: {error}\n")
    def on_completed(self):
        self.text_box.insert(tk.END, "END\n")

class KafkaListenerReact():
    def __init__(self, topic):
        self.consumer = KafkaConsumer(
            topic,
            bootstrap_servers='localhost:9092',
            auto_offset_reset='latest'
        )
    def observable_kafka(self, observer, scheduler):
        try:
            for msg in self.consumer:
                decoded_msg = msg.value.decode("utf-8")
                print(decoded_msg)
                observer.on_next(decoded_msg)
        except:
            observer.on_error("Msg Error")

KafkaGUI()
```

**Problema: la GUI se queda bloqueada** al pulsar el botón (aunque por consola sí salen los mensajes).
- `mainloop()` es un bucle infinito que atiende eventos y repinta.
- `for msg in consumer:` también es infinito y se ejecuta **dentro** del hilo de `mainloop` → el bucle de la GUI no puede seguir actualizando.

**Solución provisional: un thread** que escuche Kafka (la solución completa se verá en el Tema 3 con concurrencia):
```python
import threading
...
    def on_button_click(self):
        t1 = threading.Thread(target=self.create_observable_and_subscribe)
        t1.start()

    def create_observable_and_subscribe(self):
        topic = self.entry.get()
        kafka_listener = KafkaListenerReact(topic)
        observable = create(kafka_listener.observable_kafka)
        observable.subscribe(TextUpdater(self.text_box))
```
Así ambos bucles (GUI y Kafka) corren a la vez.

> Nota: Tkinter no es *thread-safe*; actualizar widgets desde otro hilo suele funcionar en ejemplos sencillos, pero lo robusto es encolar los datos y actualizar desde el hilo de la GUI (p. ej. con `root.after`). Es una observación añadida, no del temario.

---

## 5. Resumen / ideas clave para repasar

1. Imperativo = síncrono y bloqueante → mal para GUIs y E/S múltiple. Eventos → mejor, pero con **callback hell**. **Reactivo** = flujos de datos (streams) observables, transformables y combinables de forma declarativa.
2. **Observable** emite (`on_next`, `on_error`, `on_completed`); **Observer** se suscribe y reacciona. Creación: `create`, `of`, `from_`.
3. **Pipe + operadores** (`map`, `filter`, `merge`, `zip`, `debounceTime`…) transforman el flujo sin cambiar el observable original; se estudian con **Marble Diagrams**.
4. **Tkinter**: ventana `Tk()` + widgets + `mainloop()`. Layouts `pack` y `grid`. `command=` = callback sin paréntesis. Variables enlazadas (`StringVar`, `BooleanVar`).
5. **`partial`** fija argumentos de una función → un mismo callback sirve para muchos botones.
6. **Kafka** = broker de mensajes por *topics*; ideal fuente de flujo para una arquitectura reactiva.
7. Un bucle infinito dentro del `mainloop` **bloquea la GUI** → ejecutar la escucha en un **thread** (o corrutina) aparte.
