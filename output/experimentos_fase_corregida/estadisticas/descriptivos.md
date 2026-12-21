# Análisis estadístico

Las cifras describen medias y variabilidad observadas; no se afirma
superioridad ni se establece un veredicto. Las diferencias se acompañan
de su tamaño de efecto y de la incertidumbre asociada.

## Espera media por método

| Método | Familia | Subconjunto | n | n rutas | Media | Desv. | IC 95% |
|---|---|---|---:|---:|---:|---:|---:|
| baseline__max_pressure | baseline | no_vistas | 5 | 5 | 462.46 | 59.44 | [388.66, 536.26] |
| baseline__fixed_g30 | baseline | no_vistas | 5 | 5 | 6410.15 | 382.19 | [5935.61, 6884.70] |
| baseline__fixed_g20 | baseline | no_vistas | 5 | 5 | 7413.01 | 1647.55 | [5367.30, 9458.71] |
| baseline__fixed_g40 | baseline | no_vistas | 5 | 5 | 8719.99 | 560.25 | [8024.35, 9415.63] |
| baseline__fixed_g10 | baseline | no_vistas | 5 | 5 | 10819.42 | 2886.77 | [7235.01, 14403.82] |
| baseline__max_pressure | baseline | todas | 10 | 10 | 473.97 | 47.40 | [440.06, 507.88] |
| baseline__fixed_g30 | baseline | todas | 10 | 10 | 6430.13 | 353.70 | [6177.11, 6683.15] |
| baseline__fixed_g20 | baseline | todas | 10 | 10 | 7587.09 | 1432.30 | [6562.48, 8611.70] |
| baseline__fixed_g40 | baseline | todas | 10 | 10 | 8739.22 | 661.44 | [8266.06, 9212.39] |
| baseline__fixed_g10 | baseline | todas | 10 | 10 | 12030.51 | 3002.04 | [9882.98, 14178.05] |
| baseline__max_pressure | baseline | vistas | 5 | 5 | 485.49 | 34.52 | [442.62, 528.35] |
| baseline__fixed_g30 | baseline | vistas | 5 | 5 | 6450.10 | 366.62 | [5994.88, 6905.32] |
| baseline__fixed_g20 | baseline | vistas | 5 | 5 | 7761.17 | 1351.18 | [6083.46, 9438.87] |
| baseline__fixed_g40 | baseline | vistas | 5 | 5 | 8758.46 | 818.28 | [7742.43, 9774.48] |
| baseline__fixed_g10 | baseline | vistas | 5 | 5 | 13241.61 | 2877.02 | [9669.32, 16813.91] |
| multi__diff_waiting | rl | no_vistas | 25 | 5 | 281.17 | 36.20 | [266.22, 296.11] |
| multi__combined | rl | no_vistas | 25 | 5 | 324.90 | 50.71 | [303.97, 345.83] |
| single__combined | rl | no_vistas | 25 | 5 | 329.22 | 61.46 | [303.85, 354.60] |
| single__diff_waiting | rl | no_vistas | 25 | 5 | 329.22 | 61.46 | [303.85, 354.60] |
| multi__pressure | rl | no_vistas | 25 | 5 | 219036.51 | 122759.73 | [168363.79, 269709.24] |
| single__pressure | rl | no_vistas | 25 | 5 | 490600.46 | 217264.75 | [400917.98, 580282.94] |
| multi__diff_waiting | rl | todas | 50 | 10 | 290.49 | 30.35 | [281.86, 299.11] |
| multi__combined | rl | todas | 50 | 10 | 332.18 | 48.43 | [318.42, 345.94] |
| single__combined | rl | todas | 50 | 10 | 334.06 | 54.38 | [318.61, 349.52] |
| single__diff_waiting | rl | todas | 50 | 10 | 334.06 | 54.38 | [318.61, 349.52] |
| multi__pressure | rl | todas | 50 | 10 | 213924.84 | 120852.15 | [179579.04, 248270.64] |
| single__pressure | rl | todas | 50 | 10 | 487616.69 | 206125.61 | [429036.44, 546196.95] |
| multi__diff_waiting | rl | vistas | 25 | 5 | 299.81 | 19.72 | [291.67, 307.95] |
| single__combined | rl | vistas | 25 | 5 | 338.90 | 47.01 | [319.50, 358.31] |
| single__diff_waiting | rl | vistas | 25 | 5 | 338.90 | 47.01 | [319.50, 358.31] |
| multi__combined | rl | vistas | 25 | 5 | 339.46 | 45.90 | [320.51, 358.40] |
| multi__pressure | rl | vistas | 25 | 5 | 208813.16 | 121221.50 | [158775.39, 258850.94] |
| single__pressure | rl | vistas | 25 | 5 | 484632.93 | 198804.78 | [402570.35, 566695.51] |

## Comparaciones sobre espera media

Prueba principal: Wilcoxon pareado por ruta sobre la media de los
modelos de cada método (n = 10 rutas; 5 en los subconjuntos), con
corrección de Holm dentro de cada familia. El modelo mixto
`valor ~ método + (1|ruta) [+ (1|semilla)]` se incluye como contraste
de robustez; si no es estimable se sustituye por OLS con errores
agrupados por ruta y se anota. Mann-Whitney (no pareado) queda como
referencia secundaria.

### Entre métodos de RL (`todas`)

| Familia | A | B | Dif. (A-B) | % vs B | p Wilcoxon (Holm) | r | p mixto | p MWU (Holm) | delta |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| rl | multi__combined | multi__diff_waiting | 41.69 | 14.4% | 0.0293 | 1.00 | 3.434e-10 | 1.33e-05 | 0.54 |
| rl | multi__combined | multi__pressure | -213592.66 | -99.8% | 0.0293 | -1.00 | 7.76e-38 | 1.06e-16 | -1.00 |
| rl | multi__diff_waiting | multi__pressure | -213634.35 | -99.9% | 0.0293 | -1.00 | 7.029e-38 | 1.06e-16 | -1.00 |
| rl | multi__combined | single__pressure | -487284.51 | -99.9% | 0.0293 | -1.00 | 1.863e-66 | 1.06e-16 | -1.00 |
| rl | multi__diff_waiting | single__combined | -43.58 | -13.0% | 0.0293 | -1.00 | 4.323e-17 | 1.33e-05 | -0.55 |
| rl | multi__diff_waiting | single__diff_waiting | -43.58 | -13.0% | 0.0293 | -1.00 | 4.323e-17 | 1.33e-05 | -0.55 |
| rl | multi__pressure | single__combined | 213590.77 | 63936.9% | 0.0293 | 1.00 | 7.46e-38 | 1.06e-16 | 1.00 |
| rl | multi__diff_waiting | single__pressure | -487326.21 | -99.9% | 0.0293 | -1.00 | 1.954e-66 | 1.06e-16 | -1.00 |
| rl | single__combined | single__pressure | -487282.63 | -99.9% | 0.0293 | -1.00 | 2.096e-66 | 1.06e-16 | -1.00 |
| rl | single__diff_waiting | single__pressure | -487282.63 | -99.9% | 0.0293 | -1.00 | 2.096e-66 | 1.06e-16 | -1.00 |
| rl | multi__pressure | single__diff_waiting | 213590.77 | 63936.9% | 0.0293 | 1.00 | 7.46e-38 | 1.06e-16 | 1.00 |
| rl | multi__pressure | single__pressure | -273691.86 | -56.1% | 0.0293 | -1.00 | 5.03e-18 | 4.61e-08 | -0.67 |
| rl | multi__combined | single__combined | -1.89 | -0.6% | 1 | -0.05 | 0.8371 | 1 | -0.01 |
| rl | multi__combined | single__diff_waiting | -1.89 | -0.6% | 1 | -0.05 | 0.8371 | 1 | -0.01 |
| rl | single__combined | single__diff_waiting | 0.00 | 0.0% | 1 | 0.00 | 1 | 1 | 0.00 |

### Entre controles (`todas`)

| Familia | A | B | Dif. (A-B) | % vs B | p Wilcoxon (Holm) | r | p mixto | p MWU (Holm) | delta |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | baseline__fixed_g10 | baseline__fixed_g30 | 5600.39 | 87.1% | 0.01953 | 1.00 | 3.41e-09 | 0.001827 | 1.00 |
| baseline | baseline__fixed_g10 | baseline__max_pressure | 11556.54 | 2438.2% | 0.01953 | 1.00 | 2.817e-32 | 0.001827 | 1.00 |
| baseline | baseline__fixed_g20 | baseline__max_pressure | 7113.11 | 1500.7% | 0.01953 | 1.00 | 2.966e-53 | 0.001827 | 1.00 |
| baseline | baseline__fixed_g30 | baseline__fixed_g40 | -2309.10 | -26.4% | 0.01953 | -1.00 | 1.234e-57 | 0.001827 | -1.00 |
| baseline | baseline__fixed_g40 | baseline__max_pressure | 8265.25 | 1743.8% | 0.01953 | 1.00 | 0 | 0.001827 | 1.00 |
| baseline | baseline__fixed_g30 | baseline__max_pressure | 5956.15 | 1256.6% | 0.01953 | 1.00 | 0 | 0.001827 | 1.00 |
| baseline | baseline__fixed_g10 | baseline__fixed_g20 | 4443.43 | 58.6% | 0.02344 | 0.93 | 3.238e-05 | 0.01835 | 0.76 |
| baseline | baseline__fixed_g10 | baseline__fixed_g40 | 3291.29 | 37.7% | 0.04102 | 0.85 | 0.0003769 | 0.09363 | 0.58 |
| baseline | baseline__fixed_g20 | baseline__fixed_g40 | -1152.14 | -13.2% | 0.04102 | -0.82 | 0.0007887 | 0.2082 | -0.42 |
| baseline | baseline__fixed_g20 | baseline__fixed_g30 | 1156.96 | 18.0% | 0.04883 | 0.71 | 0.008291 | 0.2082 | 0.44 |

### RL frente a controles (`todas`)

| Familia | A | B | Dif. (A-B) | % vs B | p Wilcoxon (Holm) | r | p mixto | p MWU (Holm) | delta |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| rl_vs_baseline | multi__combined | baseline__fixed_g10 | -11698.33 | -97.2% | 0.05859 | -1.00 | 1.477e-214 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__fixed_g20 | -7254.91 | -95.6% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__fixed_g30 | -6097.95 | -94.8% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__fixed_g40 | -8407.05 | -96.2% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__max_pressure | -141.80 | -29.9% | 0.05859 | -1.00 | 2.497e-24 | 2.239e-05 | -0.94 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g10 | -11740.03 | -97.6% | 0.05859 | -1.00 | 2.052e-216 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g20 | -7296.60 | -96.2% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g30 | -6139.64 | -95.5% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g40 | -8448.74 | -96.7% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__max_pressure | -183.49 | -38.7% | 0.05859 | -1.00 | 4.738e-245 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g10 | 201894.32 | 1678.2% | 0.05859 | 1.00 | 1.287e-07 | 2.498e-05 | 0.85 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g20 | 206337.75 | 2719.6% | 0.05859 | 1.00 | 6.793e-08 | 2.239e-05 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g30 | 207494.71 | 3226.9% | 0.05859 | 1.00 | 5.712e-08 | 2.239e-05 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g40 | 205185.61 | 2347.9% | 0.05859 | 1.00 | 8.006e-08 | 2.239e-05 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__max_pressure | 213450.86 | 45034.3% | 0.05859 | 1.00 | 2.358e-08 | 2.239e-05 | 1.00 |
| rl_vs_baseline | single__combined | baseline__fixed_g10 | -11696.45 | -97.2% | 0.05859 | -1.00 | 5.189e-214 | 2.239e-05 | -1.00 |
| rl_vs_baseline | single__combined | baseline__fixed_g20 | -7253.02 | -95.6% | 0.05859 | -1.00 | 2.039e-299 | 2.239e-05 | -1.00 |
| rl_vs_baseline | single__combined | baseline__fixed_g30 | -6096.06 | -94.8% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | single__combined | baseline__fixed_g40 | -8405.16 | -96.2% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | single__combined | baseline__max_pressure | -139.91 | -29.5% | 0.05859 | -1.00 | 8.297e-23 | 2.239e-05 | -0.91 |
| rl_vs_baseline | single__diff_waiting | baseline__fixed_g10 | -11696.45 | -97.2% | 0.05859 | -1.00 | 5.189e-214 | 2.239e-05 | -1.00 |
| rl_vs_baseline | single__diff_waiting | baseline__fixed_g20 | -7253.02 | -95.6% | 0.05859 | -1.00 | 2.039e-299 | 2.239e-05 | -1.00 |
| rl_vs_baseline | single__diff_waiting | baseline__fixed_g30 | -6096.06 | -94.8% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | single__diff_waiting | baseline__fixed_g40 | -8405.16 | -96.2% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | single__diff_waiting | baseline__max_pressure | -139.91 | -29.5% | 0.05859 | -1.00 | 8.297e-23 | 2.239e-05 | -0.91 |
| rl_vs_baseline | single__pressure | baseline__fixed_g10 | 475586.18 | 3953.2% | 0.05859 | 1.00 | 2.782e-13 | 2.239e-05 | 1.00 |
| rl_vs_baseline | single__pressure | baseline__fixed_g20 | 480029.61 | 6326.9% | 0.05859 | 1.00 | 1.65e-13 | 2.239e-05 | 1.00 |
| rl_vs_baseline | single__pressure | baseline__fixed_g30 | 481186.57 | 7483.3% | 0.05859 | 1.00 | 1.445e-13 | 2.239e-05 | 1.00 |
| rl_vs_baseline | single__pressure | baseline__fixed_g40 | 478877.47 | 5479.6% | 0.05859 | 1.00 | 1.886e-13 | 2.239e-05 | 1.00 |
| rl_vs_baseline | single__pressure | baseline__max_pressure | 487142.72 | 102778.3% | 0.05859 | 1.00 | 7.239e-14 | 2.239e-05 | 1.00 |

### Entre métodos de RL (`no_vistas`)

| Familia | A | B | Dif. (A-B) | % vs B | p Wilcoxon (Holm) | r | p mixto | p MWU (Holm) | delta |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| rl | multi__combined | multi__diff_waiting | 43.74 | 15.6% | 0.9375 | 1.00 | 2.799e-06 | 0.005076 | 0.55 |
| rl | multi__combined | multi__pressure | -218711.61 | -99.9% | 0.9375 | -1.00 | 6.302e-20 | 2.123e-08 | -1.00 |
| rl | multi__diff_waiting | multi__pressure | -218755.35 | -99.9% | 0.9375 | -1.00 | 5.144e-20 | 2.123e-08 | -1.00 |
| rl | multi__combined | single__pressure | -490275.56 | -99.9% | 0.9375 | -1.00 | 2.694e-32 | 2.123e-08 | -1.00 |
| rl | multi__diff_waiting | single__combined | -48.06 | -14.6% | 0.9375 | -1.00 | 5.279e-10 | 0.008925 | -0.52 |
| rl | multi__diff_waiting | single__diff_waiting | -48.06 | -14.6% | 0.9375 | -1.00 | 5.279e-10 | 0.008925 | -0.52 |
| rl | multi__pressure | single__combined | 218707.29 | 66431.0% | 0.9375 | 1.00 | 5.248e-20 | 2.123e-08 | 1.00 |
| rl | multi__diff_waiting | single__pressure | -490319.29 | -99.9% | 0.9375 | -1.00 | 2.647e-32 | 2.123e-08 | -1.00 |
| rl | single__combined | single__pressure | -490271.23 | -99.9% | 0.9375 | -1.00 | 2.678e-32 | 2.123e-08 | -1.00 |
| rl | single__diff_waiting | single__pressure | -490271.23 | -99.9% | 0.9375 | -1.00 | 2.678e-32 | 2.123e-08 | -1.00 |
| rl | multi__pressure | single__diff_waiting | 218707.29 | 66431.0% | 0.9375 | 1.00 | 5.248e-20 | 2.123e-08 | 1.00 |
| rl | multi__pressure | single__pressure | -271563.95 | -55.4% | 0.9375 | -1.00 | 5.214e-10 | 0.0004873 | -0.66 |
| rl | multi__combined | single__combined | -4.32 | -1.3% | 1 | -0.20 | 0.7413 | 1 | 0.03 |
| rl | multi__combined | single__diff_waiting | -4.32 | -1.3% | 1 | -0.20 | 0.7413 | 1 | 0.03 |
| rl | single__combined | single__diff_waiting | 0.00 | 0.0% | 1 | 0.00 | 1 | 1 | 0.00 |

### Entre controles (`no_vistas`)

| Familia | A | B | Dif. (A-B) | % vs B | p Wilcoxon (Holm) | r | p mixto | p MWU (Holm) | delta |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | baseline__fixed_g10 | baseline__fixed_g30 | 4409.26 | 68.8% | 0.625 | 1.00 | 0.002854 | 0.07937 | 1.00 |
| baseline | baseline__fixed_g10 | baseline__max_pressure | 10356.95 | 2239.5% | 0.625 | 1.00 | 9.782e-14 | 0.07937 | 1.00 |
| baseline | baseline__fixed_g20 | baseline__max_pressure | 6950.54 | 1502.9% | 0.625 | 1.00 | 3.53e-19 | 0.07937 | 1.00 |
| baseline | baseline__fixed_g30 | baseline__fixed_g40 | -2309.84 | -26.5% | 0.625 | -1.00 | 4.389e-30 | 0.07937 | -1.00 |
| baseline | baseline__fixed_g40 | baseline__max_pressure | 8257.53 | 1785.6% | 0.625 | 1.00 | 3.807e-233 | 0.07937 | 1.00 |
| baseline | baseline__fixed_g30 | baseline__max_pressure | 5947.69 | 1286.1% | 0.625 | 1.00 | 3.961e-306 | 0.07937 | 1.00 |
| baseline | baseline__fixed_g20 | baseline__fixed_g40 | -1306.99 | -15.0% | 0.75 | -0.73 | 0.03244 | 0.9286 | -0.36 |
| baseline | baseline__fixed_g10 | baseline__fixed_g20 | 3406.41 | 46.0% | 0.75 | 0.73 | 0.07962 | 0.381 | 0.68 |
| baseline | baseline__fixed_g20 | baseline__fixed_g30 | 1002.85 | 15.6% | 0.875 | 0.47 | 0.1852 | 0.9286 | 0.28 |
| baseline | baseline__fixed_g10 | baseline__fixed_g40 | 2099.42 | 24.1% | 0.875 | 0.47 | 0.1562 | 0.9286 | 0.44 |

### RL frente a controles (`no_vistas`)

| Familia | A | B | Dif. (A-B) | % vs B | p Wilcoxon (Holm) | r | p mixto | p MWU (Holm) | delta |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| rl_vs_baseline | multi__combined | baseline__fixed_g10 | -10494.51 | -97.0% | 1 | -1.00 | 4.032e-101 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__fixed_g20 | -7088.11 | -95.6% | 1 | -1.00 | 2.183e-142 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__fixed_g30 | -6085.25 | -94.9% | 1 | -1.00 | 0 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__fixed_g40 | -8395.09 | -96.3% | 1 | -1.00 | 0 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__max_pressure | -137.56 | -29.7% | 1 | -1.00 | 2.824e-12 | 0.001221 | -0.90 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g10 | -10538.25 | -97.4% | 1 | -1.00 | 7.059e-102 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g20 | -7131.84 | -96.2% | 1 | -1.00 | 1.005e-144 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g30 | -6128.99 | -95.6% | 1 | -1.00 | 0 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g40 | -8438.83 | -96.8% | 1 | -1.00 | 0 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__max_pressure | -181.30 | -39.2% | 1 | -1.00 | 1.226e-95 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g10 | 208217.10 | 1924.5% | 1 | 1.00 | 0.0001763 | 0.0006737 | 0.94 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g20 | 211623.51 | 2854.8% | 1 | 1.00 | 0.0001383 | 0.000421 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g30 | 212626.36 | 3317.0% | 1 | 1.00 | 0.0001284 | 0.000421 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g40 | 210316.52 | 2411.9% | 1 | 1.00 | 0.000152 | 0.000421 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__max_pressure | 218574.05 | 47263.1% | 1 | 1.00 | 8.259e-05 | 0.000421 | 1.00 |
| rl_vs_baseline | single__combined | baseline__fixed_g10 | -10490.19 | -97.0% | 1 | -1.00 | 1.1e-100 | 0.000421 | -1.00 |
| rl_vs_baseline | single__combined | baseline__fixed_g20 | -7083.78 | -95.6% | 1 | -1.00 | 4.644e-140 | 0.000421 | -1.00 |
| rl_vs_baseline | single__combined | baseline__fixed_g30 | -6080.93 | -94.9% | 1 | -1.00 | 0 | 0.000421 | -1.00 |
| rl_vs_baseline | single__combined | baseline__fixed_g40 | -8390.77 | -96.2% | 1 | -1.00 | 0 | 0.000421 | -1.00 |
| rl_vs_baseline | single__combined | baseline__max_pressure | -133.24 | -28.8% | 1 | -1.00 | 2.032e-10 | 0.00233 | -0.86 |
| rl_vs_baseline | single__diff_waiting | baseline__fixed_g10 | -10490.19 | -97.0% | 1 | -1.00 | 1.1e-100 | 0.000421 | -1.00 |
| rl_vs_baseline | single__diff_waiting | baseline__fixed_g20 | -7083.78 | -95.6% | 1 | -1.00 | 4.644e-140 | 0.000421 | -1.00 |
| rl_vs_baseline | single__diff_waiting | baseline__fixed_g30 | -6080.93 | -94.9% | 1 | -1.00 | 0 | 0.000421 | -1.00 |
| rl_vs_baseline | single__diff_waiting | baseline__fixed_g40 | -8390.77 | -96.2% | 1 | -1.00 | 0 | 0.000421 | -1.00 |
| rl_vs_baseline | single__diff_waiting | baseline__max_pressure | -133.24 | -28.8% | 1 | -1.00 | 2.032e-10 | 0.00233 | -0.86 |
| rl_vs_baseline | single__pressure | baseline__fixed_g10 | 479781.04 | 4434.4% | 1 | 1.00 | 8.963e-07 | 0.000421 | 1.00 |
| rl_vs_baseline | single__pressure | baseline__fixed_g20 | 483187.45 | 6518.1% | 1 | 1.00 | 7.45e-07 | 0.000421 | 1.00 |
| rl_vs_baseline | single__pressure | baseline__fixed_g30 | 484190.31 | 7553.5% | 1 | 1.00 | 9.067e-07 | 0.000421 | 1.00 |
| rl_vs_baseline | single__pressure | baseline__fixed_g40 | 481880.47 | 5526.2% | 1 | 1.00 | 1.033e-06 | 0.000421 | 1.00 |
| rl_vs_baseline | single__pressure | baseline__max_pressure | 490138.00 | 105984.5% | 1 | 1.00 | 6.562e-07 | 0.000421 | 1.00 |

## Sensibilidad entre semillas de entrenamiento

Media de cada modelo (una semilla) sobre las rutas de prueba. Es
descriptivo: muestra cuánto cambia un mismo método al reentrenarlo.

| Método | Semilla | n rutas | Media | Desv. | IC 95% |
|---|---:|---:|---:|---:|---:|
| multi__combined | 42 | 10 | 296.50 | 29.03 | [275.73, 317.27] |
| multi__combined | 43 | 10 | 307.86 | 21.84 | [292.23, 323.48] |
| multi__combined | 44 | 10 | 292.71 | 25.36 | [274.56, 310.85] |
| multi__combined | 45 | 10 | 373.71 | 22.31 | [357.75, 389.66] |
| multi__combined | 46 | 10 | 390.13 | 29.32 | [369.15, 411.10] |
| multi__diff_waiting | 42 | 10 | 284.08 | 28.70 | [263.55, 304.61] |
| multi__diff_waiting | 43 | 10 | 313.57 | 30.97 | [291.41, 335.72] |
| multi__diff_waiting | 44 | 10 | 285.14 | 27.78 | [265.27, 305.01] |
| multi__diff_waiting | 45 | 10 | 283.91 | 29.94 | [262.49, 305.33] |
| multi__diff_waiting | 46 | 10 | 285.74 | 28.65 | [265.25, 306.24] |
| multi__pressure | 42 | 10 | 165075.08 | 46691.75 | [131673.81, 198476.34] |
| multi__pressure | 43 | 10 | 329187.21 | 3193.50 | [326902.72, 331471.70] |
| multi__pressure | 44 | 10 | 13697.31 | 970.49 | [13003.06, 14391.56] |
| multi__pressure | 45 | 10 | 320709.28 | 25491.73 | [302473.59, 338944.96] |
| multi__pressure | 46 | 10 | 240955.31 | 35156.33 | [215805.99, 266104.63] |
| single__combined | 42 | 10 | 319.23 | 33.37 | [295.35, 343.10] |
| single__combined | 43 | 10 | 410.48 | 62.26 | [365.94, 455.02] |
| single__combined | 44 | 10 | 328.97 | 34.01 | [304.64, 353.30] |
| single__combined | 45 | 10 | 301.03 | 25.07 | [283.10, 318.96] |
| single__combined | 46 | 10 | 310.62 | 27.14 | [291.20, 330.03] |
| single__diff_waiting | 42 | 10 | 319.23 | 33.37 | [295.35, 343.10] |
| single__diff_waiting | 43 | 10 | 410.48 | 62.26 | [365.94, 455.02] |
| single__diff_waiting | 44 | 10 | 328.97 | 34.01 | [304.64, 353.30] |
| single__diff_waiting | 45 | 10 | 301.03 | 25.07 | [283.10, 318.96] |
| single__diff_waiting | 46 | 10 | 310.62 | 27.14 | [291.20, 330.03] |
| single__pressure | 42 | 10 | 426212.49 | 119389.49 | [340806.39, 511618.59] |
| single__pressure | 43 | 10 | 661852.65 | 134921.47 | [565335.65, 758369.66] |
| single__pressure | 44 | 10 | 492854.19 | 2068.53 | [491374.45, 494333.93] |
| single__pressure | 45 | 10 | 690141.49 | 6924.56 | [685187.96, 695095.02] |
| single__pressure | 46 | 10 | 167022.65 | 32968.96 | [143438.07, 190607.22] |

## Nota de lectura

- `n` cuenta observaciones modelo-ruta; `n_routes` cuenta rutas y
  `n_seeds` semillas de entrenamiento.
- `vistas` usa las rutas 42-46 (también usadas al entrenar).
- `no_vistas` usa las rutas 47-51.
- Las comparaciones entre métodos de RL, entre controles y entre RL y
  controles forman familias separadas: el Holm no mezcla las tres.
- En la columna de modelo mixto, `(frontera)` indica que la varianza de
  un efecto aleatorio quedó en el límite del espacio de parámetros; el
  valor es orientativo y la prueba principal sigue siendo Wilcoxon.
- Con 5 rutas no vistas, el menor p bilateral posible de Wilcoxon es
  0.0625; sus resultados son por construcción conservadores.
- Un p-valor alto indica que los datos no permiten descartar ausencia
  de diferencia; no prueba equivalencia.
