# Proceso ETL: natalidad por provincia, Ecuador 2024

Proyecto de la asignatura **Introducción a la Inteligencia de Negocios** (UTPL).

**Pregunta:** ¿qué provincias del Ecuador presentan mayor y menor natalidad en 2024, medida como nacidos vivos por cada 1.000 habitantes?

## Fuentes (INEC, datos abiertos)

| Fuente | Archivo | Enlace |
| --- | --- | --- |
| Registro Estadístico de Nacidos Vivos 2024 | `inec_nacidosvivos_2024.csv` | https://www.ecuadorencifras.gob.ec/nacidos-vivos-y-defunciones-fetales/ |
| Estimaciones y Proyecciones de Población, revisión 2024 | `Tabulados_Estimacion_Proyeccion_v2.xlsx` | https://www.ecuadorencifras.gob.ec/estimaciones-y-proyecciones-de-poblacion-revision-2024/ |

## Estructura

```
datos_fuente/        Archivos originales del INEC, comprimidos
scripts_etl/         preparar_csv.py (Python) y Natalidad_2024_Carga_CSV.sql (MySQL 8)
datos_resultantes/   CSV preparados y tabla integrada natalidad_integrada.csv
evidencias/          Capturas de la ejecución en MySQL
```

## Cómo descomprimir los datos fuente

GitHub no admite archivos de más de 25 MB desde la web, por eso los originales están comprimidos:

- `inec_nacidosvivos_2024.zip` → descomprimir normalmente.
- El Excel está dividido en tres partes (`.z01`, `.z02`, `.zip`). Hay que descargar las tres en la misma carpeta y abrir el `.zip` con 7-Zip o WinRAR.

## Cómo reproducir el proceso

1. Descomprimir los archivos de `datos_fuente/`.
2. Ejecutar `python scripts_etl/preparar_csv.py datos_fuente datos_resultantes` (requiere `openpyxl`). Genera `nacidos_vivos_importar.csv` y `poblacion_importar.csv`.
3. En MySQL 8, activar `local_infile`, cambiar las dos rutas del `LOAD DATA LOCAL INFILE` en `Natalidad_2024_Carga_CSV.sql` por la carpeta `datos_resultantes/` y ejecutar el script.
4. El resultado queda en la tabla `natalidad_integrada` (24 filas, una por provincia).

## Resultado

- 215.607 nacidos vivos de 2024 integrados con 17.966.573 habitantes proyectados.
- Tasa nacional: 12,0 nacidos vivos por 1.000 habitantes.
- Mayor natalidad: Napo (19,10). Menor natalidad: Pichincha (9,63).
