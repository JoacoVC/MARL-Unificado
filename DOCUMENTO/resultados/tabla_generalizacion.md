Tabla 2. Desempeño en rutas vistas (42-46) y no vistas (47-51).

| Método | Vistas (IC 95 %) | No vistas (IC 95 %) | Δ no vistas vs vistas |
|---|---|---|---:|
| SARSA descentralizado · ΔW | 291,7 (282,6 – 300,9) | 272,6 (259,9 – 285,3) | -6,6 % |
| SARSA descentralizado · combinada | 336,8 (326,4 – 347,1) | 318,4 (303,5 – 333,3) | -5,4 % |
| SARSA descentralizado · presión | 331.745,3 (271.412,7 – 392.078,0) | 339.249,2 (280.777,9 – 397.720,5) | 2,3 % |
| SARSA centralizado · ΔW | 338,9 (319,5 – 358,3) | 329,2 (303,9 – 354,6) | -2,9 % |
| SARSA centralizado · combinada | 338,9 (319,5 – 358,3) | 329,2 (303,9 – 354,6) | -2,9 % |
| SARSA centralizado · presión | 484.632,9 (402.570,3 – 566.695,5) | 490.600,5 (400.918,0 – 580.282,9) | 1,2 % |
| Max-Pressure | 485,5 (442,6 – 528,4) | 462,5 (388,7 – 536,3) | -4,7 % |

Notas. Las rutas vistas son las semillas 42-46, también usadas para entrenar; las no vistas son las semillas 47-51. En las no vistas cada método de RL promedia 25 observaciones (5 semillas × 5 rutas) y Max-Pressure 5. Una diferencia positiva indica más espera con demanda nueva.
