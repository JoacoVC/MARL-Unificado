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
| multi__diff_waiting | rl | no_vistas | 25 | 5 | 272.60 | 30.83 | [259.88, 285.33] |
| multi__combined | rl | no_vistas | 25 | 5 | 318.43 | 36.08 | [303.54, 333.32] |
| single__combined | rl | no_vistas | 25 | 5 | 329.22 | 61.46 | [303.85, 354.60] |
| single__diff_waiting | rl | no_vistas | 25 | 5 | 329.22 | 61.46 | [303.85, 354.60] |
| multi__pressure | rl | no_vistas | 25 | 5 | 339249.20 | 141652.52 | [280777.91, 397720.48] |
| single__pressure | rl | no_vistas | 25 | 5 | 490600.46 | 217264.75 | [400917.98, 580282.94] |
| multi__diff_waiting | rl | todas | 50 | 10 | 282.16 | 28.28 | [274.13, 290.20] |
| multi__combined | rl | todas | 50 | 10 | 327.60 | 32.12 | [318.47, 336.73] |
| single__combined | rl | todas | 50 | 10 | 334.06 | 54.38 | [318.61, 349.52] |
| single__diff_waiting | rl | todas | 50 | 10 | 334.06 | 54.38 | [318.61, 349.52] |
| multi__pressure | rl | todas | 50 | 10 | 335497.27 | 142499.08 | [294999.48, 375995.06] |
| single__pressure | rl | todas | 50 | 10 | 487616.69 | 206125.61 | [429036.44, 546196.95] |
| multi__diff_waiting | rl | vistas | 25 | 5 | 291.73 | 22.17 | [282.58, 300.88] |
| multi__combined | rl | vistas | 25 | 5 | 336.77 | 25.10 | [326.41, 347.13] |
| single__combined | rl | vistas | 25 | 5 | 338.90 | 47.01 | [319.50, 358.31] |
| single__diff_waiting | rl | vistas | 25 | 5 | 338.90 | 47.01 | [319.50, 358.31] |
| multi__pressure | rl | vistas | 25 | 5 | 331745.34 | 146161.87 | [271412.68, 392077.99] |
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
| rl | multi__combined | multi__diff_waiting | 45.44 | 16.1% | 0.0293 | 1.00 | 3.712e-43 | 1.62e-09 | 0.74 |
| rl | multi__combined | multi__pressure | -335169.67 | -99.9% | 0.0293 | -1.00 | 2.288e-65 | 1.06e-16 | -1.00 |
| rl | multi__diff_waiting | multi__pressure | -335215.10 | -99.9% | 0.0293 | -1.00 | 2.371e-65 | 1.06e-16 | -1.00 |
| rl | multi__combined | single__pressure | -487289.09 | -99.9% | 0.0293 | -1.00 | 1.936e-66 | 1.06e-16 | -1.00 |
| rl | multi__diff_waiting | single__combined | -51.90 | -15.5% | 0.0293 | -1.00 | 7.627e-18 | 7.897e-08 | -0.66 |
| rl | multi__diff_waiting | single__diff_waiting | -51.90 | -15.5% | 0.0293 | -1.00 | 7.627e-18 | 7.897e-08 | -0.66 |
| rl | multi__pressure | single__combined | 335163.20 | 100328.8% | 0.0293 | 1.00 | 2.37e-65 | 1.06e-16 | 1.00 |
| rl | multi__diff_waiting | single__pressure | -487334.53 | -99.9% | 0.0293 | -1.00 | 1.944e-66 | 1.06e-16 | -1.00 |
| rl | single__combined | single__pressure | -487282.63 | -99.9% | 0.0293 | -1.00 | 2.096e-66 | 1.06e-16 | -1.00 |
| rl | single__diff_waiting | single__pressure | -487282.63 | -99.9% | 0.0293 | -1.00 | 2.096e-66 | 1.06e-16 | -1.00 |
| rl | multi__pressure | single__diff_waiting | 335163.20 | 100328.8% | 0.0293 | 1.00 | 2.37e-65 | 1.06e-16 | 1.00 |
| rl | multi__pressure | single__pressure | -152119.43 | -31.2% | 0.0293 | -1.00 | 8.256e-06 | 0.001776 | -0.41 |
| rl | multi__combined | single__combined | -6.46 | -1.9% | 0.4805 | -0.53 | 0.3693 | 1 | 0.03 |
| rl | multi__combined | single__diff_waiting | -6.46 | -1.9% | 0.4805 | -0.53 | 0.3693 | 1 | 0.03 |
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
| rl_vs_baseline | multi__combined | baseline__fixed_g10 | -11702.91 | -97.3% | 0.05859 | -1.00 | 2.714e-215 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__fixed_g20 | -7259.49 | -95.7% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__fixed_g30 | -6102.53 | -94.9% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__fixed_g40 | -8411.62 | -96.3% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__max_pressure | -146.37 | -30.9% | 0.05859 | -1.00 | 1.441e-85 | 2.239e-05 | -0.97 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g10 | -11748.35 | -97.7% | 0.05859 | -1.00 | 6.61e-217 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g20 | -7304.92 | -96.3% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g30 | -6147.96 | -95.6% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g40 | -8457.06 | -96.8% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__max_pressure | -191.81 | -40.5% | 0.05859 | -1.00 | 0 | 2.239e-05 | -1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g10 | 323466.75 | 2688.7% | 0.05859 | 1.00 | 9.22e-13 | 2.239e-05 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g20 | 327910.18 | 4322.0% | 0.05859 | 1.00 | 4.469e-13 | 2.239e-05 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g30 | 329067.14 | 5117.6% | 0.05859 | 1.00 | 3.695e-13 | 2.239e-05 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g40 | 326758.04 | 3739.0% | 0.05859 | 1.00 | 5.38e-13 | 2.239e-05 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__max_pressure | 335023.29 | 70683.9% | 0.05859 | 1.00 | 1.384e-13 | 2.239e-05 | 1.00 |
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
| rl | multi__combined | multi__diff_waiting | 45.83 | 16.8% | 0.9375 | 1.00 | 3.726e-27 | 0.0002117 | 0.69 |
| rl | multi__combined | multi__pressure | -338930.77 | -99.9% | 0.9375 | -1.00 | 1.438e-34 | 2.123e-08 | -1.00 |
| rl | multi__combined | single__combined | -10.79 | -3.3% | 0.9375 | -0.73 | 0.2799 | 1 | -0.02 |
| rl | multi__combined | single__diff_waiting | -10.79 | -3.3% | 0.9375 | -0.73 | 0.2799 | 1 | -0.02 |
| rl | multi__combined | single__pressure | -490282.03 | -99.9% | 0.9375 | -1.00 | 2.683e-32 | 2.123e-08 | -1.00 |
| rl | multi__diff_waiting | multi__pressure | -338976.59 | -99.9% | 0.9375 | -1.00 | 1.048e-34 | 2.123e-08 | -1.00 |
| rl | multi__diff_waiting | single__combined | -56.62 | -17.2% | 0.9375 | -1.00 | 3.332e-10 | 0.0004531 | -0.65 |
| rl | multi__diff_waiting | single__diff_waiting | -56.62 | -17.2% | 0.9375 | -1.00 | 3.332e-10 | 0.0004531 | -0.65 |
| rl | multi__diff_waiting | single__pressure | -490327.86 | -99.9% | 0.9375 | -1.00 | 2.645e-32 | 2.123e-08 | -1.00 |
| rl | multi__pressure | single__combined | 338919.97 | 102944.8% | 0.9375 | 1.00 | 1.449e-34 | 2.123e-08 | 1.00 |
| rl | multi__pressure | single__diff_waiting | 338919.97 | 102944.8% | 0.9375 | 1.00 | 1.449e-34 | 2.123e-08 | 1.00 |
| rl | multi__pressure | single__pressure | -151351.26 | -30.9% | 0.9375 | -1.00 | 0.001548 | 0.08379 | -0.38 |
| rl | single__combined | single__pressure | -490271.23 | -99.9% | 0.9375 | -1.00 | 2.678e-32 | 2.123e-08 | -1.00 |
| rl | single__diff_waiting | single__pressure | -490271.23 | -99.9% | 0.9375 | -1.00 | 2.678e-32 | 2.123e-08 | -1.00 |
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
| rl_vs_baseline | multi__combined | baseline__fixed_g10 | -10500.98 | -97.1% | 1 | -1.00 | 2.715e-101 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__fixed_g20 | -7094.58 | -95.7% | 1 | -1.00 | 2.072e-142 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__fixed_g30 | -6091.72 | -95.0% | 1 | -1.00 | 0 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__fixed_g40 | -8401.56 | -96.3% | 1 | -1.00 | 0 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__combined | baseline__max_pressure | -144.03 | -31.1% | 1 | -1.00 | 9.966e-41 | 0.000421 | -0.95 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g10 | -10546.81 | -97.5% | 1 | -1.00 | 8.481e-88 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g20 | -7140.40 | -96.3% | 1 | -1.00 | 1.456e-144 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g30 | -6137.55 | -95.7% | 1 | -1.00 | 0 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__fixed_g40 | -8447.39 | -96.9% | 1 | -1.00 | 0 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__diff_waiting | baseline__max_pressure | -189.86 | -41.1% | 1 | -1.00 | 3.695e-181 | 0.000421 | -1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g10 | 328429.78 | 3035.6% | 1 | 1.00 | 3.063e-07 | 0.000421 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g20 | 331836.19 | 4476.4% | 1 | 1.00 | 2.307e-07 | 0.000421 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g30 | 332839.04 | 5192.4% | 1 | 1.00 | 2.12e-07 | 0.000421 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__fixed_g40 | 330529.20 | 3790.5% | 1 | 1.00 | 2.86e-07 | 0.000421 | 1.00 |
| rl_vs_baseline | multi__pressure | baseline__max_pressure | 338786.73 | 73257.2% | 1 | 1.00 | 1.283e-07 | 0.000421 | 1.00 |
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
| multi__combined | 42 | 10 | 353.81 | 32.81 | [330.34, 377.29] |
| multi__combined | 43 | 10 | 320.27 | 27.22 | [300.80, 339.74] |
| multi__combined | 44 | 10 | 339.35 | 27.21 | [319.89, 358.81] |
| multi__combined | 45 | 10 | 310.19 | 24.82 | [292.44, 327.94] |
| multi__combined | 46 | 10 | 314.37 | 30.59 | [292.50, 336.25] |
| multi__diff_waiting | 42 | 10 | 281.01 | 27.88 | [261.06, 300.95] |
| multi__diff_waiting | 43 | 10 | 290.70 | 33.64 | [266.64, 314.77] |
| multi__diff_waiting | 44 | 10 | 279.26 | 28.14 | [259.13, 299.39] |
| multi__diff_waiting | 45 | 10 | 283.42 | 30.16 | [261.85, 304.99] |
| multi__diff_waiting | 46 | 10 | 276.43 | 24.76 | [258.72, 294.14] |
| multi__pressure | 42 | 10 | 193898.68 | 42415.58 | [163556.40, 224240.96] |
| multi__pressure | 43 | 10 | 328004.49 | 3237.82 | [325688.29, 330320.69] |
| multi__pressure | 44 | 10 | 168736.02 | 2376.30 | [167036.12, 170435.92] |
| multi__pressure | 45 | 10 | 492579.15 | 7182.85 | [487440.85, 497717.45] |
| multi__pressure | 46 | 10 | 494267.99 | 4800.24 | [490834.11, 497701.88] |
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
