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
scripts_etl/         preparar_csv.py, validar.py (Python) y Natalidad_2024_Carga_CSV.sql (MySQL 8)
datos_resultantes/   CSV preparados y tabla integrada natalidad_integrada.csv
evidencias/          Salida de validar.py y capturas de MySQL (ver evidencias/LEEME.md)
```

## Cómo descomprimir los datos fuente

GitHub no admite archivos de más de 25 MB desde la web, por eso los originales están comprimidos:

- `inec_nacidosvivos_2024.zip` → descomprimir normalmente.
- El Excel está dividido en tres partes (`.z01`, `.z02`, `.zip`). Hay que descargar las tres en la misma carpeta y abrir el `.zip` con 7-Zip o WinRAR.
- Alternativa sin 7-Zip (Linux, macOS o Git Bash), desde `datos_fuente/`:

  ```bash
  cat Tabulados_Estimacion_Proyeccion_v2.z01 Tabulados_Estimacion_Proyeccion_v2.z02 Tabulados_Estimacion_Proyeccion_v2.zip > joined.zip
  unzip joined.zip
  ```

  `unzip` avisa de un *offset* incorrecto, pero lo corrige y extrae `Tabulados_Estimacion_Proyeccion_v2.xlsx` (39 hojas) sin problema.

## Cómo reproducir el proceso

1. Descomprimir los archivos de `datos_fuente/`.
2. Ejecutar `python scripts_etl/preparar_csv.py datos_fuente datos_resultantes` (requiere `openpyxl`). Genera `nacidos_vivos_importar.csv` y `poblacion_importar.csv`.
3. En MySQL 8, activar `local_infile`, reemplazar el marcador `/ruta/a/` de las dos sentencias `LOAD DATA LOCAL INFILE` en `Natalidad_2024_Carga_CSV.sql` por la ruta de tu copia del repositorio y ejecutar el script. Se puede re-ejecutar: la tabla final se borra y se vuelve a crear.
4. El resultado queda en la tabla `natalidad_integrada` (24 filas, una por provincia).
5. Verificación opcional sin MySQL: `python scripts_etl/validar.py <carpeta_con_originales_descomprimidos> datos_resultantes` recalcula las cifras de control desde los archivos originales y compara fila a fila con `natalidad_integrada.csv`.

## Resultado

- 215.607 nacidos vivos de 2024 integrados con 17.966.573 habitantes proyectados. Sumando los 107 de madres residentes en el exterior se obtienen 215.714, la cifra publicada por el INEC.
- Tasa nacional: 12,0 nacidos vivos por 1.000 habitantes.
- Mayor natalidad: Napo (19,10). Menor natalidad: Pichincha (9,63).

## Evidencias

- `evidencias/validacion_python.txt`: salida real de `scripts_etl/validar.py` (todas las comprobaciones OK).
- Capturas de MySQL Workbench: la lista de capturas y lo que demuestra cada una está en `evidencias/LEEME.md`.
