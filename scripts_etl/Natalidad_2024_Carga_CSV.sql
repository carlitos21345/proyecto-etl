-- ETAPA 1. EXTRACCIÓN
CREATE DATABASE IF NOT EXISTS natalidad_ec_2024_csv
    CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE natalidad_ec_2024_csv;

CREATE TABLE IF NOT EXISTS nacidos_vivos_origen (
    id_fuente INT PRIMARY KEY,
    anio_nac VARCHAR(12),
    prov_res VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS poblacion_origen (
    codigo_provincia VARCHAR(10) PRIMARY KEY,
    provincia VARCHAR(80),
    anio VARCHAR(12),
    poblacion_proyectada VARCHAR(20)
);

-- Revisar la configuración de la conexión antes de importar.
SHOW GLOBAL VARIABLES LIKE 'local_infile';

-- Cambia las dos rutas por las de tus archivos preparados.
-- Usa / en la ruta. Los CSV preparados usan coma y finales de línea CRLF.
LOAD DATA LOCAL INFILE 'C:/Users/GAMING RTX/Documents/Codex/2026-11-25/1-descripci-n-del-proyecto-las/work/sql_basico/nacidos_vivos_importar.csv'
INTO TABLE nacidos_vivos_origen
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(id_fuente, anio_nac, prov_res);

LOAD DATA LOCAL INFILE 'C:/Users/GAMING RTX/Documents/Codex/2026-11-25/1-descripci-n-del-proyecto-las/work/sql_basico/poblacion_importar.csv'
INTO TABLE poblacion_origen
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(codigo_provincia, provincia, anio, poblacion_proyectada);

SELECT COUNT(*) AS registros_nacimientos FROM nacidos_vivos_origen;
SELECT COUNT(*) AS filas_poblacion FROM poblacion_origen;
SELECT * FROM nacidos_vivos_origen LIMIT 10;
SELECT * FROM poblacion_origen LIMIT 10;
DESC nacidos_vivos_origen;
DESC poblacion_origen;

USE natalidad_ec_2024_csv;

-- ETAPA 2. TRANSFORMACIÓN
CREATE OR REPLACE VIEW nacidos_vivos_limpios AS
SELECT id_fuente,
       CAST(TRIM(anio_nac) AS UNSIGNED) AS anio,
       UPPER(TRIM(prov_res)) AS provincia
FROM nacidos_vivos_origen
WHERE TRIM(anio_nac) = '2024'
  AND TRIM(prov_res) <> ''
  AND UPPER(TRIM(prov_res)) <> 'EXTERIOR';

CREATE OR REPLACE VIEW poblacion_limpia AS
SELECT TRIM(codigo_provincia) AS codigo_provincia,
       TRIM(provincia) AS provincia,
       CAST(TRIM(anio) AS UNSIGNED) AS anio,
       CAST(TRIM(poblacion_proyectada) AS UNSIGNED) AS poblacion_proyectada
FROM poblacion_origen
WHERE TRIM(anio) = '2024';

SELECT * FROM nacidos_vivos_limpios LIMIT 10;
SELECT * FROM poblacion_limpia LIMIT 10;
DESC nacidos_vivos_limpios;
DESC poblacion_limpia;

-- Antes del JOIN, pasar de un registro por nacimiento a uno por provincia y año.
CREATE OR REPLACE VIEW nacimientos_por_provincia AS
SELECT provincia, anio, COUNT(*) AS nacidos_vivos
FROM nacidos_vivos_limpios
GROUP BY provincia, anio;

-- Revisar si alguna provincia de nacimientos quedó sin población.
SELECT n.provincia, n.anio, n.nacidos_vivos
FROM nacimientos_por_provincia AS n
LEFT JOIN poblacion_limpia AS p
    ON n.provincia = UPPER(p.provincia) AND n.anio = p.anio
WHERE p.codigo_provincia IS NULL;

-- ETAPA 3. CARGA
-- Cargar el resultado en una tabla física, como en la práctica de clase.
CREATE TABLE IF NOT EXISTS natalidad_integrada AS
SELECT p.codigo_provincia, p.provincia, p.anio,
       n.nacidos_vivos, p.poblacion_proyectada,
       ROUND(n.nacidos_vivos * 1000.00 / p.poblacion_proyectada, 2)
           AS nacidos_vivos_por_1000
FROM nacimientos_por_provincia AS n
INNER JOIN poblacion_limpia AS p
    ON n.provincia = UPPER(p.provincia) AND n.anio = p.anio;

-- Validación de la carga.
SELECT COUNT(*) AS registros_originales FROM nacidos_vivos_origen;
SELECT COUNT(*) AS registros_de_otros_anios
FROM nacidos_vivos_origen WHERE TRIM(anio_nac) <> '2024';
SELECT COUNT(*) AS exterior_en_2024
FROM nacidos_vivos_origen
WHERE TRIM(anio_nac) = '2024' AND UPPER(TRIM(prov_res)) = 'EXTERIOR';

SELECT COUNT(*) AS provincias,
       COUNT(DISTINCT codigo_provincia) AS codigos_distintos,
       SUM(nacidos_vivos) AS nacimientos_integrados,
       SUM(poblacion_proyectada = 0) AS poblaciones_en_cero
FROM natalidad_integrada;

DESC natalidad_integrada;
SELECT * FROM natalidad_integrada ORDER BY codigo_provincia;

