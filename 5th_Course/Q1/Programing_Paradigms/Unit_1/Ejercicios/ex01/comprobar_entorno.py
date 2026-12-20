#!/usr/bin/env python3
"""ex01 · Comprobación del entorno de trabajo.

Uso:
    python comprobar_entorno.py

Muestra la versión de Python, el intérprete que se está usando, si hay un
entorno virtual activo y, si es posible, las dependencias instaladas.
"""

import subprocess
import sys
import sysconfig


def esta_en_venv() -> bool:
    """Devuelve True si hay un entorno virtual activo."""
    # sys.prefix apunta al entorno actual; base_prefix, a la instalación base.
    return sys.prefix != sys.base_prefix


def nombre_entorno() -> str:
    return sys.prefix.rsplit("/", 1)[-1]


def dependencias() -> list[str]:
    """Lista paquetes instalados (vacía si pip no está disponible)."""
    try:
        salida = subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            capture_output=True,
            text=True,
            check=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []
    return [linea for linea in salida.stdout.splitlines() if linea]


def main() -> None:
    print("=" * 60)
    print("COMPROBACIÓN DEL ENTORNO")
    print("=" * 60)
    print(f"Versión de Python : {sys.version.split()[0]}")
    print(f"Implementación    : {sys.implementation.name}")
    print(f"Intérprete        : {sys.executable}")
    print(f"Plataforma        : {sysconfig.get_platform()}")

    if esta_en_venv():
        print(f"Entorno virtual   : SÍ (activo: {nombre_entorno()})")
        print(f"Base de Python    : {sys.base_prefix}")
    else:
        print("Entorno virtual   : NO (usando la instalación global)")

    deps = dependencias()
    print(f"Dependencias      : {len(deps)} paquetes")
    for dep in deps:
        print(f"  - {dep}")

    print("-" * 60)
    print("Si 'Entorno virtual' dice NO, activa tu venv antes de instalar nada:")
    print("  source venv/bin/activate      # Linux/macOS")
    print("  venv\\Scripts\\activate        # Windows CMD")
    print("  venv\\Scripts\\Activate.ps1    # Windows PowerShell")


if __name__ == "__main__":
    main()
