# Resultados para el artículo

Generado por `preparar_resultados.py` a partir de
`output/experimentos/resultados.csv` y
`output/experimentos/estadisticas/descriptivos.csv`.
No modifica el documento: son los insumos para reemplazar cifras y figuras.

## Tablas

| Archivo | Contenido |
|---|---|
| `tabla_principal.md` / `.csv` | Espera, detenidos y velocidad por método, con DE e IC 95 % |
| `tabla_generalizacion.md` / `.csv` | Rutas vistas (42-46) vs no vistas (47-51) |
| `tabla_comparaciones.md` | Contrastes principales con Wilcoxon+Holm, Mann-Whitney+Holm y modelo mixto |

## Figuras

| Archivo | Contenido |
|---|---|
| `fig_espera_paneles.png` | Espera media con IC 95 %: RL y Max-Pressure en un panel, ciclos fijos en otro |
| `fig_espera_log.png` | Los once métodos en escala logarítmica |
| `fig_arquitectura.png` | Descentralizado vs centralizado para cada recompensa |
| `fig_generalizacion.png` | Rutas vistas vs no vistas |
| `fig_por_ruta.png` | Espera media por ruta; panel aparte para la recompensa de presión |
| `fig_dispersion.png` | Dispersión por observación modelo-ruta |
| `fig_entrenamiento.png` | Evolución de la espera durante los 10 episodios de entrenamiento |

## Texto

`nota_presion.md` contiene el resultado, el mecanismo y la lectura propuesta de
la recompensa de presión, lista para integrar en resultados y limitaciones.

## Convenciones

- Las cifras usan coma decimal y punto de millares.
- `fig_espera_paneles.png`, `fig_por_ruta.png` y `fig_dispersion.png` separan
  los métodos por escalas: mezclar la recompensa de presión (10^5 s), los ciclos
  fijos (10^3-10^4 s) y el resto (10^2 s) en un solo eje oculta las diferencias.
- En la arquitectura centralizada, «ΔW» y «combinada» coinciden porque la
  recompensa combinada usa `w2 = 0` y queda proporcional a ΔW.
- `fig_entrenamiento.png` usa escala logarítmica: con escala lineal, la curva de
  la recompensa de presión aplasta a las demás.
