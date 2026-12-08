# Nota sobre la recompensa de presión

Texto propuesto para la sección de resultados y para las limitaciones. Cada párrafo va en una sola línea para que se pegue completo en el documento.

## Resultado

La recompensa de presión de sumo-rl, `r = N_sal − N_ent` sobre el conjunto de carriles de la intersección, produjo un comportamiento degenerado en las dos arquitecturas. Con cinco semillas de entrenamiento y diez rutas de prueba, la espera media fue de 335.497 s en la arquitectura descentralizada y de 487.617 s en la centralizada, frente a 282 s del mismo descentralizado con la recompensa de diferencia de espera. La red queda saturada: 146,8 y 198,7 vehículos detenidos en promedio frente a 20,4, con velocidades medias de 1,29 y 0,77 m/s frente a 5,70 m/s.

## Mecanismo

`r = N_sal − N_ent` premia vaciar los carriles de salida y penaliza tener vehículos en los de entrada, sin término de espera, de equidad ni de coordinación entre intersecciones. En este corredor los carriles de salida de J17 son los de entrada de J18, de modo que ambos agentes reciben señales contrapuestas sobre los mismos vehículos. El agente aprende además a concentrar el verde: en una corrida de diagnóstico de 1200 s con el modelo entrenado, el 75 % del tiempo de verde de J17 se destinó a una sola fase y el 61-64 % en la arquitectura centralizada, pese a que el límite de verde de 60 s ya estaba activo y el propio límite forzó rotaciones. Las fases postergadas no descargan, la cola desborda el cruce anterior y la espera acumulada crece de forma sostenida hasta el final del episodio.

## Comprobación del signo opuesto

Antes de atribuir el resultado al diseño de la recompensa, se comprobó si el problema era el signo. Se repitió el entrenamiento con `r = N_ent − N_sal`, el mismo criterio que maximiza el control Max-Pressure al comparar fases, durante ocho episodios y con el límite de verde activo. La variante invertida es aún peor: 717.875 s de espera acumulada en la arquitectura descentralizada y 714.409 s en la centralizada, frente a 193.719 y 507.531 s con el signo nativo, sobre la misma ruta de prueba. La red queda prácticamente detenida, con 246 y 217 vehículos parados de 264 y 229 presentes, y velocidades de 0,58 y 0,63 m/s. Tampoco hay tendencia de mejora durante el entrenamiento: la espera oscila entre 250.000 y 570.000 s sin descender.

El motivo es que `r = N_ent − N_sal` sobre el conjunto de la intersección premia tener los accesos llenos y las salidas vacías, de modo que **servir tráfico reduce la recompensa**. Su óptimo es dejar los vehículos esperando en los accesos, y eso es lo que aprende: en el diagnóstico de 1200 s concentra el 66-85 % del verde de cada cruce en una sola fase. La presión solo aporta como regla relativa de comparación entre fases candidatas, que es como la usa Max-Pressure, no como suma escalar a maximizar.

## Lectura

Es un resultado negativo reproducible, no un fallo de ejecución ni de configuración. La recompensa se conserva en el artículo porque forma parte de la comparación entre recompensas y porque su comportamiento ilustra un riesgo concreto del diseño de recompensas en control semafórico: una señal que solo cuenta ocupación de carriles puede favorecer el desalojo local a costa de la red. La comprobación con el signo opuesto descarta que se trate de una elección de signo desafortunada y sitúa el problema en el propio uso de la presión como objetivo escalar. Se reporta como limitación y no como evidencia en contra del aprendizaje por refuerzo.

## Cifras de referencia

| Método | Espera media (s) | Detenidos | Velocidad (m/s) |
|---|---:|---:|---:|
| Descentralizado · presión | 335.497,3 | 146,8 | 1,29 |
| Centralizado · presión | 487.616,7 | 198,7 | 0,77 |
| Descentralizado · ΔW (referencia) | 282,2 | 20,4 | 5,70 |

## Comprobación del signo (ruta 42, modelo de la semilla 42)

| Variante | Espera total (veh·s) | Por vehículo (s) | Vehículos | Detenidos | Velocidad (m/s) |
|---|---:|---:|---:|---:|---:|
| ΔW | 305 | 5 | 58,1 | 22,2 | 5,46 |
| Presión nativa `N_sal − N_ent` | 193.719 | 1.016 | 182,7 | 152,6 | 1,26 |
| Presión invertida `N_ent − N_sal` · descentralizado | 717.875 | 2.574 | 264,1 | 246,0 | 0,58 |
| Presión invertida `N_ent − N_sal` · centralizado | 714.409 | 3.007 | 228,8 | 216,7 | 0,63 |

Las filas de presión invertida provienen de un entrenamiento de ocho episodios con la semilla 42, no de las cinco semillas del protocolo; se incluyen como comprobación del mecanismo, no como resultado principal. Datos en `output/_diag_presion_invertida/`.
