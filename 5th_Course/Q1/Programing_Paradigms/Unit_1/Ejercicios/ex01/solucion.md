# ex01 · Solución

> Intenta el [enunciado](README.md) antes de leer esto.

## 1.1 · Comandos

```bash
mkdir papr_venv_demo && cd papr_venv_demo
python -m venv venv                 # 1. crear

# 2. activar según sistema
source venv/bin/activate           # Linux / macOS
venv\Scripts\activate              # Windows CMD
venv\Scripts\Activate.ps1          # Windows PowerShell

pip install requests               # 3. instalar en el entorno
pip list                           # 4. comprobar dentro
pip freeze > requirements.txt      # 5. congelar
deactivate                         # 6. desactivar

pip list | grep requests           # fuera del entorno: no aparece
```

Salida esperada de `comprobar_entorno.py` con el venv activo:

```
Entorno virtual   : SÍ (activo: venv)
Dependencias      : 3 paquetes
  - certifi==...
  - requests==...
  - urllib3==...
```

## 1.2 · Preguntas

1. Porque solo hay **una instalación global** y dos proyectos pueden necesitar
   versiones incompatibles de la misma librería. El venv aísla dependencias por
   proyecto.
2. Una **copia del intérprete** (enlaces al binario) y los directorios de
   librerías (`lib/`, `bin/`/`Scripts/`), incluido su propio `pip`. Es un entorno
   autocontenido.
3. `pip install -r requirements.txt` (con el venv activado).
4. `==2.31.0` fija **exactamente** esa versión (reproducibilidad). `>=2.0.0`
   permite cualquier versión compatible hacia arriba (flexibilidad, riesgo de
   incompatibilidades).
5. La carpeta `venv/` (o `.venv/`): contiene binarios del entorno, pesa mucho y
   es específica de cada máquina/SO. Se reconstruye con `requirements.txt`. Se
   añade a `.gitignore`.

## 1.3 · Qué observar al ejecutar el script

- Dentro del venv: `sys.prefix` ≠ `sys.base_prefix` y `sys.executable` apunta a
  `.../venv/bin/python`.
- Fuera: ambos prefijos coinciden y `sys.executable` apunta a la instalación
  global.
- VS Code puede estar usando otro intérprete: compruébalo con la esquina inferior
  derecha o `Ctrl+Shift+P → Python: Select Interpreter`.
