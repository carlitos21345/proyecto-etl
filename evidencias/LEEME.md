# Evidencias

## Contenido actual

- `validacion_python.txt`: salida real de `scripts_etl/validar.py`, que recalcula las cifras de control desde los archivos originales del INEC (sin MySQL) y compara fila a fila con `datos_resultantes/natalidad_integrada.csv`.

## Capturas de MySQL Workbench

Tomadas el 27/11/2026 al ejecutar `scripts_etl/Natalidad_2024_Carga_CSV.sql` en MySQL 8.0 (Workbench 8.0 CE), con `/ruta/a/` reemplazado por la ruta local de `datos_resultantes/` y `SET GLOBAL local_infile = 1;` antes del `LOAD DATA`. Las 33 sentencias terminaron sin errores.

| Archivo | Qué demuestra |
| --- | --- |
| `01_conteos_load_data.png` | Los conteos después del `LOAD DATA`: 217.986 registros de nacimientos y 24 filas de población. |
| `02_left_join_sin_pareja_0_filas.png` | El `LEFT JOIN` de provincias sin pareja devuelve 0 filas, así que ninguna provincia se pierde en la integración. |
| `03_natalidad_integrada.png` | `SELECT * FROM natalidad_integrada`: las 24 provincias con nacimientos, población y tasa por 1.000 habitantes. |
| `04_validaciones.png` | Las consultas de validación: otros años (2.272), exterior 2024 (107), 215.607 integrados + 107 = 215.714 y población total 17.966.573. |

En `04_validaciones.png` las consultas de validación del script se juntaron en un solo `SELECT` con subconsultas, para ver todos los valores en una misma cuadrícula de Workbench. Son las mismas condiciones del script, ejecutadas sobre las tablas recién cargadas.
