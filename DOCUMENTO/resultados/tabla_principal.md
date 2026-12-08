Tabla 1. Resultados del protocolo (10 rutas de prueba, 5 semillas de entrenamiento).

| Método | n | Espera media (s) | DE | IC 95 % | Detenidos | Vel. (m/s) | vs Max-Pressure |
|---|---:|---:|---:|---|---:|---:|---:|
| SARSA descentralizado · ΔW | 50 | 282,2 | 28,3 | 274,1 – 290,2 | 20,4 | 5,70 | -40,5 % |
| SARSA descentralizado · combinada | 50 | 327,6 | 32,1 | 318,5 – 336,7 | 23,2 | 5,30 | -30,9 % |
| SARSA descentralizado · presión | 50 | 335.497,3 | 142.499,1 | 294.999,5 – 375.995,1 | 146,8 | 1,29 | 70.683,9 % |
| SARSA centralizado · ΔW | 50 | 334,1 | 54,4 | 318,6 – 349,5 | 22,5 | 5,47 | -29,5 % |
| SARSA centralizado · combinada | 50 | 334,1 | 54,4 | 318,6 – 349,5 | 22,5 | 5,47 | -29,5 % |
| SARSA centralizado · presión | 50 | 487.616,7 | 206.125,6 | 429.036,4 – 546.196,9 | 198,7 | 0,77 | 102.778,3 % |
| Max-Pressure | 10 | 474,0 | 47,4 | 440,1 – 507,9 | 23,3 | 5,56 | 0,0 % |
| Ciclo fijo 10 s | 10 | 12.030,5 | 3.002,0 | 9.883,0 – 14.178,0 | 129,9 | 1,54 | 2.438,2 % |
| Ciclo fijo 20 s | 10 | 7.587,1 | 1.432,3 | 6.562,5 – 8.611,7 | 128,0 | 1,75 | 1.500,7 % |
| Ciclo fijo 30 s | 10 | 6.430,1 | 353,7 | 6.177,1 – 6.683,1 | 144,8 | 1,64 | 1.256,6 % |
| Ciclo fijo 40 s | 10 | 8.739,2 | 661,4 | 8.266,1 – 9.212,4 | 148,5 | 1,65 | 1.743,8 % |

Notas. n = número de observaciones modelo-ruta (50 para RL: 5 semillas × 10 rutas; 10 para los controles, que no dependen de semilla). DE = desviación estándar entre observaciones; IC 95 % calculado con t de Student. Detenidos y velocidad son medias temporales del sistema. «vs Max-Pressure» es la diferencia porcentual respecto de la espera media de Max-Pressure; los valores negativos indican menos espera. Los cuatro ciclos fijos se reportan por separado y no se elige un verde «óptimo» entre ellos.
