# Tema 1 · Paradigmas de programación y programación funcional

> Asignatura PAPR (Paradigmas de Programación) · Lenguaje: Python ≥ 3.9

---

## 1. Qué es un paradigma de programación

- **Paradigma** = modelo que define un *estilo fundamental* de programar y sirve de base para desarrollar software. El concepto surge en **1978**.
- Ofrece abstracciones (funciones, variables, objetos, flujos de datos…) que nos aíslan de la arquitectura del sistema.
- Un lenguaje **no tiene por qué seguir un solo paradigma**: la mayoría de los modernos son **multiparadigma**. La elección del paradigma depende más del diseño del desarrollador que del lenguaje.
- Objetivo común de todos: **modularidad** → mejor eficiencia, menor coste de mantenimiento y, además, limitar el alcance del software (seguridad).

### Mapa de paradigmas

```
Paradigmas
├── IMPERATIVO ("cómo")
│   ├── Estructurado
│   ├── Procedimental
│   └── Orientado a objetos (POO)
└── DECLARATIVO ("qué")
    ├── Funcional
    └── Reactivo
```

---

## 2. Programación imperativa

Es el paradigma más antiguo. Se define **paso a paso cómo** obtener el resultado mediante sentencias que **cambian el estado** (los datos) del programa. Ejecución **secuencial y determinista**. (Analogía: receta de cocina.)

Lenguajes cercanos al sistema (memoria, bits, registros) → mucho código para tareas simples. Ejemplos: C/C++, Java, Pascal, Cobol, FORTRAN, C#, Python.

### 2.1 Programación estructurada (1966)
- Mejora claridad, calidad y tiempo de desarrollo usando solo subrutinas y funciones.
- Elimina `GoTo` (saltos incontrolados) → evita el **código espagueti**.
- **Teorema de Böhm-Jacopini**: cualquier algoritmo computable se expresa con solo 3 estructuras:
  1. **Secuencia**
  2. **Selección** (`if / else`)
  3. **Iteración** (`while / for`)
- Ventajas: programas más fáciles de entender, estructura clara, pruebas y depuración más sencillas, menor coste de mantenimiento y desarrollo más rápido.

### 2.2 Programación procedimental
- Deriva de la estructurada. Introduce la **llamada a procedimientos** (funciones): reutilización, menos longitud, mejor legibilidad. Los procesadores dan soporte hardware (pila, instrucciones de llamada).
- Tipos de variables:
  - **Locales**: solo existen dentro del procedimiento (se crean y destruyen con él).
  - **Globales**: no ligadas a un procedimiento concreto.

### 2.3 Programación orientada a objetos
Organiza el diseño en torno a **objetos** (datos + comportamiento) en lugar de funciones y lógica. Muy adecuada para programas grandes, complejos, mantenidos activamente y trabajo colaborativo.

| Principio | Significado |
|---|---|
| **Encapsulación** | La implementación queda dentro del objeto; los demás solo llaman a métodos públicos (seguridad). |
| **Abstracción** | Solo se exponen los mecanismos internos relevantes para manipularlo. |
| **Herencia** | Reutilización de código. |
| **Polimorfismo** | Un objeto puede adoptar varias "formas" según el contexto. |

---

## 3. Programación declarativa

Describe **qué** resultado se quiere (condiciones, afirmaciones, transformaciones) sin indicar **cómo** obtenerlo. Reduce efectos secundarios. Se suele definir como "todo lo que no es imperativo". **No es excluyente** con el imperativo: a menudo se escriben procedimientos imperativos para luego usarlos de forma declarativa.

**Ventajas**: alto nivel de abstracción (programas compactos), permite optimizar cambiando el procedimiento interno sin tocar el algoritmo, desarrollo muy rápido (ideal para prototipado ágil).

**Lenguajes puramente declarativos**: HTML/CSS, SQL, Haskell, Prolog.
- SQL: indicas qué datos quieres; el motor decide cómo obtenerlos.
- HTML: describes elementos y aspecto; el navegador renderiza.

**Imperativo vs declarativo (idea):**
```python
# Imperativo: cómo, paso a paso (modifica estado)
res = []
for x in lista:
    if x > 100:
        res.append(x)

# Declarativo: qué quiero
res = list(filter(lambda x: x > 100, lista))
```

### 3.1 Funcional
Deriva de la procedimental; trata las funciones como **cualquier otra entidad** del lenguaje (se detalla en el apartado 6).

### 3.2 Reactivo
Trabaja con **flujos de datos asíncronos**; los datos se propagan y los módulos "reaccionan" ejecutando eventos al recibirlos. Se basa en el **patrón Observer**.

- **Imperativo (polling)**: bucle `while(!exit){ if(checkData()) receive(); }` → la CPU está siempre ocupada.
- **Reactivo**: el módulo es *notificado* y solo trabaja cuando llega un dato → libera CPU. Se invierte el diseño tradicional de E/S (los datos se **empujan** al cliente en vez de pedirlos).

Un sistema reactivo es: **Responsivo** (cumple tiempos de respuesta), **Resiliente** (sigue respondiendo ante errores), **Elástico** (sigue respondiendo ante más carga) y **Orientado a mensajes** (bajo acoplamiento, mensajes asíncronos).

---

## 4. Programación multiparadigma y comparativa

| Paradigma | Principios clave | Ventajas | Desventajas | Usos habituales |
|---|---|---|---|---|
| **Imperativo** | Secuencia de instrucciones que modifican el estado | Control detallado, determinista, fácil en problemas simples | Más errores por efectos secundarios; poco expresivo en alto nivel | Sistemas, videojuegos, hardware |
| **Estructurado** | Subparadigma del imperativo; secuencia/condicional/bucles | Código claro y mantenible; evita espagueti | Menos flexible en bajo nivel muy específico | Propósito general, algoritmos educativos |
| **Procedimental** | Subparadigma del estructurado; procedimientos reutilizables | Reutilización, claridad, modularidad | Dependencia de globales si se estructura mal | Aplicaciones científicas, scripts, CLI |
| **Orientado a objetos** | Objetos con datos y comportamiento | Modularidad, herencia, encapsulación, polimorfismo | Curva de aprendizaje; riesgo de complejidad | Empresariales, videojuegos, sistemas complejos |
| **Declarativo** | Describe el "qué" | Abstracción, poco código, fácil cambiar implementación | Menos control del flujo; depende de optimizaciones internas | BBDD, web, reglas de negocio |
| **Funcional** | Funciones puras, inmutabilidad, composición | Predecible, fácil de testear, ideal para paralelismo | Curva inicial; a veces más memoria | Proceso de datos, matemáticas, concurrencia |
| **Reactivo** | Flujos asíncronos + propagación de eventos (Observer) | Escalable, tiempo real, bajo acoplamiento, buena E/S | Complejidad (asincronía, errores); depuración difícil | UI reactivas, streaming, IoT, event-driven |
| **Multiparadigma** | Combina varios | Flexibilidad y adaptabilidad | Riesgo de mezcla incoherente sin disciplina | Apps complejas con distintos enfoques por capa |

### Paradigmas que implementa cada lenguaje

| Lenguaje | Paradigmas |
|---|---|
| **C** | Imperativo, Estructurado, Procedimental |
| **Java** | Imperativo, OO, Funcional (limitado), Multiparadigma |
| **C++** | Imperativo, OO, Funcional (limitado), Multiparadigma |
| **Python** | Imperativo, Estructurado, Procedimental, OO, Funcional, Declarativo (parcial), Reactivo, Multiparadigma |
| **JavaScript** | Imperativo, OO (prototipos), Funcional, Declarativo (parcial), Reactivo (con librerías), Multiparadigma |
| **SQL / CSS / HTML** | Declarativo |

### Aplicación práctica y tendencias
- **Datos** → funcional (transformar/filtrar, paralelizable). **Web** → declarativo (HTML/CSS) y frameworks reactivos. **Automatización** → imperativo (control paso a paso). **Apps híbridas** → POO para la estructura, imperativo para el flujo y funcional para colecciones.
- Ejemplo e-commerce: declarativo (interfaz y consultas BD) + imperativo (lógica de negocio) + funcional (filtrar/transformar productos y pedidos).
- Tendencias: más funcional en lenguajes imperativos (Java, Python, C#), arquitecturas reactivas/distribuidas, generación de código con IA, y valoración creciente de la modularidad y la ausencia de efectos secundarios.

---

## 5. Entorno de trabajo: Python y entornos virtuales

- Python es **interpretado** (necesita un intérprete que traduzca en tiempo real) y multiparadigma.
- **Instalación (Windows)**: Python ≥ 3.9, incluyendo las librerías **tcl/tk** (necesarias para Tkinter). **VS Code** con extensiones **Python** y **Jupyter**.
- PowerShell: habilitar scripts sin firmar (como administrador):
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy Unrestricted -Scope CurrentUser
  ```

### Entornos virtuales (`venv`)
**Problema**: dos programas pueden necesitar versiones incompatibles de una misma librería (p. ej. `requests==1.2.3` vs `requests>=2.0.0`) y solo hay una instalación global. **Solución**: un entorno aislado por proyecto (copia de la instalación de Python). Anaconda, Miniforge, etc. se apoyan en `venv`.

```bash
python -m venv nombre_del_entorno          # crear

nombre_del_entorno\Scripts\activate         # Windows (CMD)
nombre_del_entorno\Scripts\Activate.ps1     # Windows (PowerShell)
source nombre_del_entorno/bin/activate      # macOS / Linux

pip install requests                        # solo se instala dentro del entorno
```
VS Code pregunta qué entorno usar al ejecutar un script.

---

## 6. Programación funcional

### 6.1 Conceptos base
Se basa en **evaluar funciones puras** e **inmutabilidad de datos**, inspirándose en la matemática funcional. Implica mucha recursividad y llamadas anidadas. En Python no es el eje principal, pero se puede aprovechar (Haskell, Clojure sí son casi 100 % funcionales).

- **Función pura**: mismos argumentos → mismo resultado; la salida depende solo de las entradas y **no tiene efectos secundarios** (no modifica globales, no escribe en disco…).
- **Inmutabilidad**: los datos no se modifican; si hay que cambiarlos se crea una nueva estructura. Simplifica concurrencia y depuración.

**Ventajas**
- *Alto nivel*: se describe el resultado, no los pasos.
- *Transparencia*: comportamiento solo depende de entradas/salidas → depuración y mantenimiento fáciles.
- *Paralelización*: sin efectos secundarios ni dependencias ocultas, es fácil ejecutarlas concurrentemente.

### 6.2 Funciones como objetos de primera clase
Un lenguaje soporta el paradigma si una función puede **(1) recibir una función como argumento** y **(2) devolver una función**. En Python todo es un objeto, incluidas las funciones (tienen atributo "invocable"), por lo que se pueden tratar como cualquier variable.

```python
def func():
    print("I am function func()!")

another_name = func      # alias (sin paréntesis: NO se ejecuta)
another_name()
print(another_name)      # <function func at 0x...> (sigue apuntando a "func")

objects = ["cat", func, 42]   # guardar en lista
objects[1]()                  # invocar desde la lista
d = {"cat": 1, func: 2, 42: 3}  # como clave o valor de diccionario
```

**Devolver una función** (y definir funciones dentro de funciones):
```python
def outer():
    def inner():
        print("I am function inner()!")
    return inner

function = outer()   # guarda inner
function()
outer()()            # 1.º () ejecuta outer, 2.º () ejecuta inner
```

> ⚠️ **No confundir** pasar una función con pasar el *resultado* de una función. `printText(helloText())` (en C) ejecuta antes `helloText` y pasa su resultado: **no** es programación funcional. Pasar la función es `outer(inner)` — **sin paréntesis**.

### 6.3 Callbacks
Un **callback** es una función que se pasa como argumento a otra para que esta la ejecute más tarde (al ocurrir un evento, completar una operación o delegar lógica). Conserva el contexto accesible al definirse (**clausura**) y su invocación la controla la función receptora.

```python
def inner():
    print("I am function inner()!")
def outer(function):
    function()          # aquí se invoca, con paréntesis
outer(inner)            # aquí se pasa, sin paréntesis
```

**Ejemplo con `sorted` y `key`**: `sorted` ordena por valor numérico/ASCII; el argumento `key` es una función que devuelve el criterio.
```python
animals = ["ferret", "vole", "dog", "gecko"]
sorted(animals, key=len)                  # ['dog','vole','gecko','ferret']
sorted(animals, key=len, reverse=True)    # ['ferret','gecko','vole','dog']

# Ejercicio: orden descendente por longitud SIN reverse
def reverse_len(s):
    return -len(s)
sorted(animals, key=reverse_len)
```

#### Ejercicio: edad de una mascota
`edad_de_mi_mascota(edad, edad_func)` recibe la edad y una función de conversión (perro ×7, gato ×5, pez ×12).
```python
def edad_de_mi_mascota(edad, edad_func):
    return edad_func(edad)

def edad_func_perro(edad): return edad * 7
def edad_func_gato(edad):  return edad * 5
def edad_func_pez(edad):   return edad * 12

edad = 4
print(edad_de_mi_mascota(edad, edad_func_perro))   # 28
print(edad_de_mi_mascota(edad, edad_func_gato))    # 20
print(edad_de_mi_mascota(edad, edad_func_pez))     # 48
```

#### Ejercicio: callbacks con `requests` y la API OMDB
Objetivo: función que hace una petición GET **sin** tratar los datos ni mostrar resultado/error; eso lo deciden los callbacks `on_success` / `on_error` (desacoplamiento total → función genérica reutilizable).

Requisitos: `pip install requests Pillow` y una API KEY gratuita de https://www.omdbapi.com/ (uso educativo). Búsqueda: `http://www.omdbapi.com/?apikey=<API_KEY>&s=interstellar` (`s` = búsqueda). Devuelve JSON con la clave `"Search"`.

Notas de `requests`: `response.status_code == 200` indica éxito; `response.json()` o `json.loads(response.content)` convierten a diccionario.

**Versión 1 – mostrar título, año y póster:**
```python
import requests, json

def make_get_request(url, on_success, on_error):   # antes llamada get_movie_data
    response = requests.get(url)
    if response.status_code == 200:
        on_success(response.content)
    else:
        on_error(f"{response.status_code}")

def success_func(data):
    first = json.loads(data)["Search"][0]
    print(f"{first['Title']} - {first['Year']}: {first['Poster']}")

def error_func(error_msg):
    print(f"Error: {error_msg}")

url = "http://www.omdbapi.com/?apikey=<API_KEY>&s=interstellar"
make_get_request(url, success_func, error_func)
```

**Versión 2 – además descargar el póster** (siempre usando la misma `make_get_request`, invocada dos veces encadenando callbacks):
```python
import requests, json
from PIL import Image
from io import BytesIO

def make_get_request(url, on_success, on_error):
    response = requests.get(url)
    if response.status_code == 200:
        on_success(response.content)
    else:
        on_error(f"{response.status_code}")

def success_get_movie_func(data):
    first_result = json.loads(data)["Search"][0]
    url_poster = first_result["Poster"]
    print(url_poster)
    make_get_request(url_poster, success_get_poster_func, error_func)

def success_get_poster_func(data):
    img = Image.open(BytesIO(data))     # bytes -> imagen
    img.save("poster.jpg")
    print("image saved")

def error_func(error_msg):
    print(f"Error: {error_msg}")

title = input()
url_omdb = f"http://www.omdbapi.com/?apikey=<API_KEY>&s={title}"
make_get_request(url_omdb, success_get_movie_func, error_func)
```

### 6.4 Funciones anónimas (`lambda`)
Funciones sin nombre, definidas "sobre la marcha" y pensadas para uso directo. Evitan llenar el programa de funciones minúsculas que se usan una sola vez.

```
lambda <lista_parámetros>: <expresión>
```
```python
lambda s: s[::-1]                         # invierte un string
reverse = lambda s: s[::-1]               # se puede asignar a un alias
(lambda s: s[::-1])("I am a string")      # uso directo
(lambda x1, x2, x3: (x1 + x2 + x3) / 3)(9, 6, 6)   # varios parámetros
callable(lambda s: s[::-1])               # True -> es invocable
```
- Limitación: **una única expresión** (no admite lógica compleja ni variables locales/declaraciones).
- `callable(obj)` indica si un objeto puede invocarse.

### 6.5 Operadores funcionales

| Operador | Qué hace | Firma | Devuelve |
|---|---|---|---|
| `map` | Aplica una función a **cada elemento** | `map(f, it1, it2, …)` | iterador |
| `filter` | Se queda con los elementos donde `f` devuelve `True` | `filter(f, it)` (un solo iterable) | iterador |
| `reduce` | Combina los elementos por pares hasta obtener **un único valor** | `reduce(f, it)` (`from functools import reduce`) | valor |

#### `map`
Sustituye a un bucle `for/while` explícito. **Es perezoso (lazy)**: no ejecuta nada hasta que se recorre o se convierte (`list(...)`, `for`).
```python
def reverse(s): return s[::-1]
animals = ["cat", "dog", "hedgehog", "gecko"]

list(map(reverse, animals))                       # con función
list(map(lambda s: s[::-1], animals))             # con lambda

"+".join(map(str, [1, 2, 3, 4, 5]))               # '1+2+3+4+5' (convertir a str antes de unir)

# Varios iterables: nº de iterables = nº de argumentos de f
def f(a, b, c): return a + b + c
list(map(f, [1,2,3], [10,20,30], [100,200,300]))  # [111, 222, 333]
```
Ejercicios resueltos:
```python
# 1) Triplicar elementos
lista = [1, 3, 5, 6, 2, 10]
print(list(map(lambda x: 3*x, lista)))

# 2) Imprimir todos los elementos
# map(lambda s: print(s), lista) NO imprime nada (es perezoso); hay que consumirlo:
for _ in map(print, lista):   # se puede pasar print directamente
    pass

# 3) Mayúsculas/minúsculas y eliminar duplicados
def change_cases(s):
    return str(s).upper(), str(s).lower()
lista = ['a', 'b', 'E', 'f', 'a', 'i', 'o', 'U', 'a']
print(set(map(change_cases, lista)))    # set elimina duplicados
```

#### `filter`
```python
list(filter(lambda x: x > 100, [1, 111, 2, 222, 3, 333]))   # [111, 222, 333]

# Pares (range)
list(filter(lambda x: x % 2 == 0, range(20)))

# Palabras en MAYÚSCULA
lista = ["cat","Cat","CAT","dog","Dog","DOG","emu","Emu","EMU"]
list(filter(str.isupper, lista))        # ['CAT', 'DOG', 'EMU']
```
> ⚠️ Pasar `str.isupper` **sin paréntesis**; con `str.isupper()` se invoca en ese punto y da error.

#### `reduce`
No es del core: `from functools import reduce`. Acumula de izquierda a derecha: `reduce(f, [1,2,3,4,5])` = `f(f(f(f(1,2),3),4),5)`.
```python
from functools import reduce

reduce(lambda x, y: x + y, [1, 2, 3, 4, 5])                  # 15
reduce(lambda x, y: x + y, ["cat", "dog", "hedgehog"])       # 'catdoghedgehog'

# Espacios entre palabras: combinar map + reduce
reduce(lambda x, y: x + y, map(lambda s: s + " ", ["cat","dog","gecko"]))

# Ejercicio: máximo de una lista con reduce
def maximo(x, y):
    return x if x > y else y
reduce(maximo, [5, 23, 8, 10, 35, 42, 6, 15])                # 42
```

---

## 7. Resumen / ideas clave para repasar

1. Paradigma = estilo fundamental de programar; casi todos los lenguajes modernos son **multiparadigma**.
2. **Imperativo** (cómo, estado mutable, secuencial): estructurado → procedimental → POO. **Declarativo** (qué): funcional y reactivo.
3. Böhm-Jacopini: secuencia + selección + iteración bastan (adiós `GoTo`).
4. **Reactivo** = flujos asíncronos + patrón Observer; evita el *polling* y libera CPU.
5. `venv` aísla dependencias por proyecto.
6. **Funcional** = funciones puras + inmutabilidad + funciones de primera clase (recibir y devolver funciones).
7. **Callback** = función pasada para ejecutarse después; permite **desacoplar** (p. ej. `make_get_request(url, on_success, on_error)`). Pasar la función, **no** su resultado.
8. `lambda` = función anónima de una sola expresión. `map` transforma, `filter` selecciona, `reduce` agrega. `map`/`filter` devuelven iteradores *perezosos*.
