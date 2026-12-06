#!/usr/bin/env bash
# evidencias_sha256.sh
#
# Calcula las huellas SHA-256 de las seis entregas auditadas (evidencias
# E-01 a E-06 del Anexo B) y las imprime como una tabla Markdown lista
# para pegar en el borrador.
#
# Uso:
#   ./evidencias_sha256.sh <U1_TravelMate> <U2_TravelMate> \
#       <U1_Cocina> <U2_Cocina> <U1_Generalista> <U2_Generalista>
#
# Cada argumento es la ruta al archivo original de la entrega, en el mismo
# orden que ocupa en el registro de evidencias. Si falta alguno o no existe,
# el script avisa y termina con error.
#
# Requiere: sha256sum (coreutils).

set -euo pipefail

ids=("E-01" "E-02" "E-03" "E-04" "E-05" "E-06")
nombres=(
  "U1 TravelMate"
  "U2 TravelMate"
  "U1 Cocina"
  "U2 Cocina"
  "U1 Generalista"
  "U2 Generalista"
)

if [ "$#" -ne "${#ids[@]}" ]; then
  echo "Uso: $0 <U1_TravelMate> <U2_TravelMate> <U1_Cocina> <U2_Cocina> <U1_Generalista> <U2_Generalista>" >&2
  exit 1
fi

archivos=("$@")

printf '| ID | Archivo | SHA-256 |\n'
printf '|---|---|---|\n'

for i in "${!ids[@]}"; do
  archivo="${archivos[$i]}"
  if [ ! -f "$archivo" ]; then
    echo "No existe el archivo de ${ids[$i]}: $archivo" >&2
    exit 1
  fi
  read -r hash _ < <(sha256sum -- "$archivo")
  printf '| %s | %s | %s |\n' "${ids[$i]}" "${nombres[$i]}" "$hash"
done
