"""Verificación independiente del ETL (sin MySQL).

Recalcula las cifras de control desde los archivos ORIGINALES del INEC
(no desde los CSV preparados) y compara fila a fila el resultado con
datos_resultantes/natalidad_integrada.csv.

Uso:
  python validar.py <carpeta_con_originales_descomprimidos> <carpeta_datos_resultantes>

La primera carpeta debe contener inec_nacidosvivos_2024.csv y
Tabulados_Estimacion_Proyeccion_v2.xlsx (ver README: cómo descomprimir).
Sale con código 1 si alguna comprobación falla.
"""
import csv
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import openpyxl

ANIO = 2024
src = Path(sys.argv[1])
res = Path(sys.argv[2])
fallos = []


def check(nombre, obtenido, esperado):
    ok = obtenido == esperado
    if not ok:
        fallos.append(nombre)
    print(f"[{'OK' if ok else 'FALLA'}] {nombre}: {obtenido} (esperado {esperado})")


def norm(texto):
    """Mayúsculas y sin espacios extra, como UPPER(TRIM()) en MySQL.

    La intercalación utf8mb4_0900_ai_ci también ignora tildes al comparar,
    así que se quitan para emparejar igual que el JOIN del script SQL.
    """
    t = unicodedata.normalize("NFD", str(texto).strip().upper())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


# 1) Nacidos vivos: archivo original de 47 columnas.
with open(src / "inec_nacidosvivos_2024.csv", encoding="utf-8-sig", newline="") as f:
    reader = csv.reader(f, delimiter=";")
    cabecera = next(reader)
    filas = list(reader)

print(f"Columnas del CSV original: {len(cabecera)}")
check("Filas totales del registro", len(filas), 217986)

i_anio = cabecera.index("anio_nac")
i_prov = cabecera.index("prov_res")
i_emb = cabecera.index("p_emb")

otros_anios = sum(1 for r in filas if r[i_anio].strip() != str(ANIO))
check("Registros de otros años de nacimiento", otros_anios, 2272)

exterior = [r for r in filas if norm(r[i_prov]) == "EXTERIOR"]
exterior_2024 = sum(1 for r in exterior if r[i_anio].strip() == str(ANIO))
check("Madres residentes en el exterior (todos los años)", len(exterior), 109)
check("Madres residentes en el exterior (2024)", exterior_2024, 107)

# Filas idénticas en las 47 columnas.
conteo = Counter(tuple(r) for r in filas)
grupos = {fila: n for fila, n in conteo.items() if n > 1}
check("Grupos de filas idénticas (47 columnas)", len(grupos), 39)
tipos = Counter(fila[i_emb] for fila in grupos)
print(f"     Tipo de embarazo en esos grupos: {dict(tipos)}")
print(f"     Tamaño de los grupos: {dict(Counter(grupos.values()))}")

limpios = [r for r in filas
           if r[i_anio].strip() == str(ANIO)
           and r[i_prov].strip() != ""
           and norm(r[i_prov]) != "EXTERIOR"]
check("Nacimientos 2024 integrables (sin exterior ni vacíos)", len(limpios), 215607)
total_2024 = sum(1 for r in filas if r[i_anio].strip() == str(ANIO))
check("Nacimientos 2024 incluido exterior (cifra INEC)", total_2024, 215714)
check("Integrados + exterior 2024", len(limpios) + exterior_2024, 215714)

nac_prov = Counter(norm(r[i_prov]) for r in limpios)

# 2) Población: hoja 2.3, fila "Total" de cada provincia, columna Total 2024.
wb = openpyxl.load_workbook(src / "Tabulados_Estimacion_Proyeccion_v2.xlsx",
                            read_only=True, data_only=True)
print(f"Hojas del libro Excel: {len(wb.sheetnames)}")
ws = wb["2.3"]
hoja = list(ws.iter_rows(values_only=True))
col_total = hoja[13].index(ANIO) + 2
pob = {}
for r in hoja[15:]:
    cod, prov, etapa, total = r[1], r[2], r[3], r[col_total]
    if cod is None or prov is None or total is None:
        continue
    if str(etapa).strip() != "Total":
        continue
    pob[str(cod).strip()] = (str(prov).strip(), int(total))

check("Provincias con población", len(pob), 24)
check("Población total proyectada 2024", sum(t for _, t in pob.values()), 17966573)

# 3) Emparejamiento (equivale al LEFT JOIN ... WHERE p.codigo_provincia IS NULL).
por_nombre = {norm(p): (c, p, t) for c, (p, t) in pob.items()}
sin_pareja = sorted(set(nac_prov) - set(por_nombre))
check("Provincias de nacimientos sin pareja en población", len(sin_pareja), 0)
if sin_pareja:
    print(f"     Sin pareja: {sin_pareja}")

calculado = {}
for nombre, n in nac_prov.items():
    if nombre in por_nombre:
        c, p, t = por_nombre[nombre]
        calculado[c] = (p, n, t, round(n * 1000 / t, 2))

nac_int = sum(v[1] for v in calculado.values())
pob_int = sum(v[2] for v in calculado.values())
check("Nacimientos en la tabla integrada", nac_int, 215607)
print(f"Tasa nacional: {nac_int * 1000 / pob_int:.1f} por 1.000 habitantes")
mayor = max(calculado.values(), key=lambda v: v[3])
menor = min(calculado.values(), key=lambda v: v[3])
print(f"Mayor natalidad: {mayor[0]} ({mayor[3]:.2f}); menor: {menor[0]} ({menor[3]:.2f})")

# 4) Comparación fila a fila con datos_resultantes/natalidad_integrada.csv.
with open(res / "natalidad_integrada.csv", encoding="utf-8-sig", newline="") as f:
    publicado = {r["codigo_provincia"]: r for r in csv.DictReader(f)}

check("Filas en natalidad_integrada.csv", len(publicado), len(calculado))
diferencias = 0
for c in sorted(set(calculado) | set(publicado)):
    if c not in calculado or c not in publicado:
        print(f"     {c}: falta en uno de los dos lados")
        diferencias += 1
        continue
    p, n, t, tasa = calculado[c]
    r = publicado[c]
    iguales = (r["provincia"] == p and int(r["anio"]) == ANIO
               and int(r["nacidos_vivos"]) == n
               and int(r["poblacion_proyectada"]) == t
               and abs(float(r["nacidos_vivos_por_1000"]) - tasa) < 0.005)
    if not iguales:
        print(f"     {c}: calculado {calculado[c]} / publicado {dict(r)}")
        diferencias += 1
check("Filas distintas entre lo recalculado y natalidad_integrada.csv", diferencias, 0)

print()
print("RESULTADO:", "todas las comprobaciones OK" if not fallos
      else f"{len(fallos)} comprobaciones fallaron: {fallos}")
sys.exit(1 if fallos else 0)
