# ex01 · Entorno de trabajo

**Temario:** Unidad 1 §5 · **Tipo:** guiado · **Dificultad:** ⭐☆☆

## Objetivos

- Crear y activar un **entorno virtual** (`venv`).
- Instalar dependencias aisladas y congelarlas en `requirements.txt`.
- Comprobar qué intérprete ejecuta realmente tu script.

---

## 1.1 · Crea el entorno paso a paso

En una carpeta nueva llamada `papr_venv_demo`:

1. Crea el entorno virtual `venv`.
2. Actívalo (Linux/macOS, Windows CMD y PowerShell).
3. Instala `requests` dentro del entorno.
4. Comprueba que `pip list` lo muestra y que fuera del entorno no está.
5. Congela las dependencias en `requirements.txt`.
6. Desactívalo.

> Pista: `python -m venv venv` · `source venv/bin/activate` ·
> `venv\Scripts\activate` · `pip install requests` · `pip freeze > requirements.txt`.

## 1.2 · Preguntas

1. ¿Por qué no basta con instalar todo en el Python global?
2. ¿Qué copia exactamente `python -m venv venv` en el directorio?
3. ¿Qué comando reproduce el entorno en otra máquina a partir de `requirements.txt`?
4. `requirements.txt` con `requests==2.31.0` frente a `requests>=2.0.0`:
   ¿qué implica cada notación?
5. ¿Qué fichero de tu proyecto deberías **no** subir a git y por qué?

## 1.3 · Script de comprobación

Completa (o ejecuta directamente) [`comprobar_entorno.py`](comprobar_entorno.py):

- Debe mostrar la versión de Python, la ruta del intérprete y si está dentro de un
  entorno virtual.
- Debe listar las dependencias instaladas del entorno (si `pip` está disponible).

Ejecútalo **con el venv activado** y **sin él**, y compara la salida.
