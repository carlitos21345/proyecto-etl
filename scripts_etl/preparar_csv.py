"""Preparación previa a la carga en MySQL.

Genera los dos CSV que lee Natalidad_2024_Carga_CSV.sql:
  - nacidos_vivos_importar.csv : id_fuente, anio_nac, prov_res
  - poblacion_importar.csv     : codigo_provincia, provincia, anio, poblacion_proyectada

Uso: python preparar_csv.py <carpeta_datos_fuente> <carpeta_salida>
"""
import csv
import sys
from pathlib import Path

import openpyxl

ANIO = 2024
src = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)

# 1) Nacidos vivos: CSV del INEC separado por ';' con BOM y 47 columnas.
#    Solo se conservan las columnas que necesita la integración.
with open(src / "inec_nacidosvivos_2024.csv", encoding="utf-8-sig", newline="") as f_in, \
     open(out / "nacidos_vivos_importar.csv", "w", encoding="utf-8", newline="") as f_out:
    reader = csv.DictReader(f_in, delimiter=";")
    writer = csv.writer(f_out, lineterminator="\r\n")
    writer.writerow(["id_fuente", "anio_nac", "prov_res"])
    for i, row in enumerate(reader, start=1):
        writer.writerow([i, row["anio_nac"], row["prov_res"]])

# 2) Población: hoja 2.3 (etapas de vida por sexo, nivel provincial).
#    Se toma la fila "Total" (suma de las etapas de vida) y la columna Total
#    (hombres + mujeres) del año 2024. Se descartan las filas por etapa
#    para no contar dos veces la población, y la fila "Total Nacional".
wb = openpyxl.load_workbook(src / "Tabulados_Estimacion_Proyeccion_v2.xlsx",
                            read_only=True, data_only=True)
ws = wb["2.3"]
filas = list(ws.iter_rows(values_only=True))
anios = filas[13]                      # fila 14: años
col_total = anios.index(ANIO) + 2      # Hombre, Mujer, Total
pob = {}
for r in filas[15:]:
    cod, prov, etapa, total = r[1], r[2], r[3], r[col_total]
    if cod is None or prov is None or total is None:
        continue
    if str(etapa).strip() != "Total":
        continue
    pob[(str(cod).strip(), str(prov).strip())] = int(total)

with open(out / "poblacion_importar.csv", "w", encoding="utf-8", newline="") as f_out:
    writer = csv.writer(f_out, lineterminator="\r\n")
    writer.writerow(["codigo_provincia", "provincia", "anio", "poblacion_proyectada"])
    for (cod, prov), total in sorted(pob.items()):
        writer.writerow([cod, prov, ANIO, total])

print("Listo:", out)
