# Registro de cambios — Manuscrito 9639

Fecha: 28 de diciembre de 2026 (archivos reorganizados el 30 de diciembre de 2026)

- **Versión enviada de referencia:** `DOCUMENTO/versiones_anteriores/00_manuscrito_original_enviado.docx` (copia local, fuera de Git)
- **Fuente documental revisada:** `DOCUMENTO/versiones_anteriores/03_manuscrito_revisado_antes_revision_9639.docx` (sin modificar)
- **Versión revisada:** `DOCUMENTO/revision_9639/manuscrito_9639_revisado.docx`
- **Versión revisada con cambios resaltados:** `DOCUMENTO/revision_9639/manuscrito_9639_revisado_cambios_resaltados.docx` (copia local, fuera de Git)
- **Carta de respuesta:** `DOCUMENTO/revision_9639/carta_respuesta_revisores_9639.docx`

> Este registro sustituye, para la versión final revisada, al archivo
> `DOCUMENTO/versiones_anteriores/04_registro_cambios_revision_anterior.md` (que no se ha modificado). Los archivos
> originales del proyecto no se tocaron. La versión revisada conserva el bloque de
> autoría, filiaciones, ORCID y correo de la versión fuente.

## 1. Título, autoría y estructura

- Se adopta el título sugerido por el comité editorial:
  - **Español:** «Control semafórico centralizado y descentralizado con True
    Online SARSA(λ): efecto de la arquitectura y la recompensa en dos
    intersecciones».
  - **Inglés:** «Centralized vs. Decentralized Traffic Signal Control with True
    Online SARSA(λ): Effect of Architecture and Reward Function in a
    Two-Intersection Corridor».
- Se sustituye la denominación «agente único vs. multiagente» por la
  caracterización real del estudio: **arquitectura centralizada** (un agente
  para ambos semáforos, 16 acciones conjuntas) y **arquitectura
  descentralizada** (dos agentes independientes que observan la fase activa
  del semáforo vecino, 4 acciones por agente).
- Se conserva el bloque de autoría, filiaciones, ORCID y correo de la versión
  fuente en las dos copias generadas para revisión.
- Se establece el orden de autoría José Joaquín Vergara Cartagena, Leober
  Arturo Duran Raudales y Juan Pablo Hoyos Sánchez, y se reordenan las
  afiliaciones y ORCID en consecuencia. Se verificó en el registro público de
  ORCID que cada identificador corresponde a su autor:
  - José Joaquín Vergara Cartagena: `0009-0002-1609-565X`.
  - Leober Arturo Duran Raudales: `0009-0005-0650-9056`.
  - Juan Pablo Hoyos Sánchez: `0000-0002-1844-9127`.
- Se aplican estilos de encabezado y se corrige la jerarquía y numeración de
  secciones:
  - 1 Introducción; 1.1 Estado del arte.
  - 2 Metodología; 2.1 Simulador SUMO (2.1.1, 2.1.2); 2.2 Librería sumo-rl;
    2.3 Agente SARSA (2.3.1, 2.3.2); 2.4 Función de recompensa (2.4.1–2.4.3);
    2.5 Diseño del experimento (Fases I–III); 2.6 Análisis estadístico.
  - 3 Resultados; 3.1 Escenario centralizado (3.1.1–3.1.3); 3.2 Escenario
    descentralizado (3.2.1–3.2.3); 3.3 Comparación entre arquitecturas
    (3.3.1–3.3.3).
  - 4 Discusión; 4.1 Implicaciones para los Objetivos de Desarrollo Sostenible.
  - 5 Conclusiones; 5.1 Limitaciones.
  - 6 Declaraciones (6.1–6.4); 7 Disponibilidad del código y los datos;
    Referencias.
- Se actualiza el índice / tabla de contenido para reflejar la estructura final.
- Se corrigen números de sección duplicados de versiones previas (por ejemplo,
  3.2.2 y 3.2.3 figuraban como 3.1.2 y 3.1.3) y se eliminan párrafos
  introductorios duplicados de la Metodología.

## 2. Resumen y Abstract

- Se reescriben **Resumen** y **Abstract** como resúmenes estructurados con
  exactamente cinco apartados:
  - Español: Objetivo, Metodología, Resultados, Discusión, Conclusiones.
  - Inglés: Objective, Methodology, Results, Discussion, Conclusions.
- Extensión final:
  - Resumen en español: **248 palabras** (límite 250).
  - Abstract en inglés: **246 palabras** (límite 250).
- Se elimina la cifra de «40 %» sin intervalo de confianza y se modulan los
  verbos de demostración por formulaciones condicionales.
- Se informa el resultado principal con su magnitud, unidades y prueba:
  reducción del **13,04 %** de la espera total con ΔW en la arquitectura
  descentralizada (290,49 frente a 334,06 veh·s; p = 0,001953; Holm = 0,0293),
  ausencia de diferencia con la recompensa combinada (p = 0,9219) y saturación
  con la recompensa nativa de presión.
- Se describen la calibración 11 × 11 con cinco repeticiones y los pesos
  congelados, las cinco semillas, las diez rutas y el análisis estadístico.
- **Palabras clave:** se corrige «ARMA» por «MARL», se eliminan duplicidades y
  se unifica «SUMO» / «MARL».

## 3. Introducción y estado del arte

- Se enmarca el trabajo en la comparación entre control centralizado y
  descentralizado, con énfasis en reproducibilidad y protocolo experimental.
- Se corrigen faltas y concordancias del estado del arte y se reordenan las
  citas según su primera aparición en el texto (estilo IEEE).
- Se mantiene la revisión de literatura sobre RL, MARL, control semafórico y
  librerías de simulación, actualizada con las referencias verificadas.

## 4. Metodología

### 4.1 Simulación, sumo-rl y agente SARSA (2.1–2.3)

- Se unifica el formato de títulos y se corrigen erratas de las secciones
  2.1–2.4.
- Se precisa que el entorno se construye siempre con `single_agent=False` y
  que la arquitectura se selecciona en el YAML (`Mode`).
- Se describe la observación de sumo-rl tal como se implementa: vector one-hot
  de la fase activa, indicador de tiempo mínimo de verde más amarillo,
  densidad y cola normalizadas en [0, 1] por carril; la arquitectura
  descentralizada añade el vector one-hot de la fase activa del semáforo
  vecino.
- Se corrige y explicita el límite de verde máximo (`Max_green`), impuesto por
  el agente (`SarsaAgent._apply_max_green` y `MaxPressureAgent._select_phase`)
  porque sumo-rl 1.4.5 no lo aplica; se describe el paso a la fase verde
  siguiente en orden cíclico.
- Se precisa la forma de las funciones de valor con aproximación lineal de
  Fourier, la actualización True Online SARSA(λ), el error de TD y la traza de
  elegibilidad; se corrigen erratas matemáticas y de estilo.
- Se corrigen «PettingZoo», «API estándar», «hiperparámetros» y otras
  erratas de las secciones 2.2–2.3.

### 4.2 Función de recompensa y pesos (2.4)

- **2.4.1 Diferencia de tiempo de espera:** se describe la señal ΔW y su
  implementación en sumo-rl.
- **2.4.2 Presión vehicular:** se define \(P = N_\text{ent} - N_\text{sal}\) y
  se explicita que la recompensa nativa de presión de sumo-rl es
  \(r = N_\text{sal} - N_\text{ent} = -P\).
- **2.4.3 Recompensa combinada:** se explicita la forma implementada
  \(r = w_1 \Delta W - w_2(N_\text{sal} - N_\text{ent}) = w_1 \Delta W + w_2 P\)
  y la diferencia de signo respecto de la presión nativa; se describe el
  criterio de selección de \(w_1 \in \{0,\ldots,10\}\) y
  \(w_2 \in [0.0, 1.0]\) con paso 0.1.
- Se conservan los resultados de calibración y las superficies de respuesta
  reportados en el manuscrito (véase sección 7 de este registro).

### 4.3 Diseño experimental (2.5)

- **Fase I — Calibración de la recompensa combinada:** malla de 11 × 11
  combinaciones, con cinco repeticiones por combinación y por arquitectura:
  605 corridas para la arquitectura centralizada y 605 para la descentralizada
  (1210 en total), sobre la ruta de entrenamiento (semilla 42, 7200 s) con los
  hiperparámetros de la Tabla 1. Se declara que los pesos se congelaron en
  (3.0, 0.0) para la arquitectura centralizada y (6.0, 0.3) para la
  descentralizada, y que el barrido se realizó una sola vez.
- **Fase II — Entrenamiento:** cinco semillas de entrenamiento (42–46), diez
  episodios por semilla, 7200 s por episodio, intervalo de decisión de 5 s,
  amarillo de 3 s, verde mínimo de 5 s y máximo de 60 s; se congelan los
  modelos entrenados.
- **Fase III — Pruebas de generalización:** evaluación sin aprendizaje en diez
  rutas (semillas 42–51): cinco vistas (42–46) y cinco no vistas (47–51).
- **Controles:** cuatro líneas base de ciclo fijo con verde de 10, 20, 30 y
  40 s por fase y 3 s de amarillo (ciclos completos de 52, 92, 132 y 172 s),
  reportadas por separado, y Max-Pressure como control adicional.
- Se explicitan `max_depart_delay = -1` y `time_to_teleport = -1`.
- Se corrige la descripción antigua de semillas y validación (15/25/33/50/67)
  por el protocolo finalmente ejecutado.

### 4.4 Análisis estadístico (2.6, sección nueva)

- Se añade la definición de la métrica primaria (media temporal de
  `system_total_waiting_time`, en veh·s) y de las cuatro métricas
  complementarias (`max_stopped`, `mean_stopped`,
  `mean_waiting_time_per_vehicle`, `mean_speed`), aclarando que caracterizan
  a los vehículos presentes y no son retardo por viaje.
- Se describe la unidad experimental (ruta), el diseño cruzado y el cálculo de
  medias, desviaciones estándar e intervalos de confianza al 95 %.
- Prueba primaria: Wilcoxon de rangos con signo pareado por ruta sobre las
  medias por método (n = 10 rutas; n = 5 en vistas y no vistas), con
  corrección de Holm dentro de cada familia (RL, controles y RL frente a
  controles), métrica y subconjunto; tamaño de efecto rango-biserial.
- Pruebas secundarias: Mann-Whitney sobre observaciones modelo-ruta con delta
  de Cliff, advertida su dependencia; modelo lineal mixto con efectos
  aleatorios de ruta y semilla (o OLS agrupado por ruta como alternativa).
- Se indica que con cinco rutas no vistas el mínimo p bilateral de Wilcoxon es
  0,0625 y se adopta un nivel de significancia de 0,05.

## 5. Resultados (sección 3)

- Se actualizan todos los resultados a la fase corregida del vector de fase y
  a la métrica de espera del sistema.
- **3.1.1 y 3.2.1 Optimización de pesos:** se conservan el protocolo de
  calibración, los resultados y las **Figuras 6 y 9** (superficies de
  respuesta tridimensionales y mapas de calor). Se precisa que la selección
  corresponde al mínimo de la malla evaluada y no necesariamente a un óptimo
  global continuo:
  - Centralizada: \(w_1 = 3.0\), \(w_2 = 0.0\); espera media por debajo de
    450 s en la región azul.
  - Descentralizada: \(w_1 = 6.0\), \(w_2 = 0.3\); valle pronunciado con
    espera aproximada de 320–330 s.
- **3.1.2 y 3.2.2 Entrenamiento:** se actualizan las curvas de entrenamiento
  (Figuras 7 y 10), con la superposición de ΔW y recompensa combinada cuando
  \(w_2 = 0\), y se documenta la degradación/saturación con la recompensa
  nativa de presión.
- **3.1.3 y 3.2.3 Pruebas:** se reportan medias, DE, IC 95 %, rutas vistas y
  no vistas, métricas secundarias y desempeño de los controles, con las
  Figuras 8 y 11 actualizadas.
- **3.3 Comparación entre arquitecturas:** se comparan las arquitecturas con
  las Figuras 12–14 y la **Tabla 2**:
  - Recompensa combinada: sin diferencia en la métrica primaria (332,18 vs
    334,06 veh·s; p = 0,9219; Holm = 1,000).
  - ΔW: reducción del 13,04 % con la arquitectura descentralizada (290,49 vs
    334,06 veh·s; p = 0,001953; Holm = 0,0293; rango-biserial = −1,000).
  - Presión: saturación en ambas arquitecturas (213.924,84 vs 487.616,69
    veh·s), frente a 473,97 veh·s de Max-Pressure; se explicita que la
    diferencia porcentual (−56,13 %) no debe interpretarse como ventaja
    operativa.
- Se añade el mecanismo de la saturación con presión: la señal nativa
  \(r = N_\text{sal} - N_\text{ent}\) premia vaciar salidas y penaliza ocupar
  entradas, sin término de espera ni coordinación, y en el corredor las
  salidas de J17 son las entradas de J18.
- Se añade la Tabla 2 con el resumen de métricas de los once métodos y su nota
  explicativa.

## 6. Discusión, ODS, conclusiones y limitaciones

- **Sección 4 (Discusión, nueva):** resume tres hallazgos (ventaja de la
  descentralizada con ΔW; ausencia de diferencia con la combinada; saturación
  con presión), interpreta la ventaja desde el espacio de decisión (16 acciones
  conjuntas frente a 4 por agente), discute la calibración de la recompensa
  combinada en una única ruta, matiza los valores p frente a Max-Pressure tras
  Holm (0,05859) y comenta implicaciones para políticas públicas y despliegue.
- **Sección 4.1 (ODS, nueva):** relaciona los resultados con el ODS 11 (Meta
  11.2) y el ODS 9 (Metas 9.1 y 9.4), señalando que no se midieron emisiones,
  consumo ni siniestralidad y que la vinculación es potencial.
- **Sección 5 (Conclusiones):** reescrita con lenguaje condicional; se corrige
  «16 estados» por «16 acciones conjuntas»; se declara la extrapolación a
  corredores mayores como hipótesis no evaluada; se resume el resultado
  negativo de la recompensa de presión.
- **Sección 5.1 (Limitaciones):** ampliada con red de dos intersecciones,
  imposibilidad de aislar la causa de las diferencias entre arquitecturas,
  demanda sintética de un solo patrón, métricas que no incluyen vehículos que
  no entran en la red, ausencia de emisiones/siniestralidad, saturación con
  presión, cinco semillas y limitación de la calibración a una única ruta de
  entrenamiento con cinco repeticiones.

## 7. Superficies de respuesta y figuras (6 y 9)

- **Se conservan sin retirar** las Figuras 6 y 9 (superficies de respuesta
  tridimensionales / mapas de calor) y los resultados de calibración del
  manuscrito. No se añadieron ni eliminaron resultados, figuras ni barridos de
  calibración.
- Únicamente se corrigió la redacción para precisar que el valor seleccionado
  es el mínimo observado en la malla evaluada, no necesariamente un óptimo
  global, y se mantuvieron los valores reportados (\(w_1, w_2\), umbral
  < 450 s y rango 320–330 s).
- Las 14 figuras conservan su numeración original (Figuras 1–14) y se verificó
  que todas las llamadas en el texto coincidan con sus epígrafes. Los epígrafes
  se actualizaron para describir las gráficas y sus escalas.
- Figuras 1–5: geometría, fases semafóricas, diagramas de flujo de ambas
  arquitecturas y ejemplo de presión vehicular.
- Figuras 6 y 9: superficies de respuesta y optimización paramétrica
  (calibración).
- Figuras 7, 8, 10 y 11: evolución del entrenamiento y distribución de
  métricas en pruebas para ambas arquitecturas.
- Figuras 12–14: comparaciones entre arquitecturas para recompensa combinada,
  ΔW y presión, respectivamente.

## 8. Tablas

- **Tabla 1 (hiperparámetros):** se corrige el formato de \(5 \times 10^{-5}\),
  «Factor de elegibilidad» por «Factor de trazas» y «Política de exploración»
  por «Tasa de exploración»; se unifica el formato del título.
- **Tabla 2 (nueva):** resumen de métricas de prueba de los once métodos
  (seis modelos SARSA y cinco controles) con media ± DE, IC 95 % para la
  métrica primaria y nota sobre unidades y tamaño de muestra.

## 9. Declaraciones y disponibilidad (secciones 6 y 7, nuevas)

- Se añade la **Sección 6 Declaraciones** con:
  - 6.1 Financiación.
  - 6.2 Conflicto de intereses.
  - 6.3 Contribuciones de los autores (CRediT).
  - 6.4 Uso de inteligencia artificial.
- Se añade la **Sección 7 Disponibilidad del código y los datos**, que
  describe el depósito Zenodo (código, configuración, rutas, resultados,
  modelos, figuras), las versiones Python 3.10 / SUMO 1.29 / sumo-rl y la
  disponibilidad para revisores a través del sistema editorial.
- Las secciones 6.1–6.4 y 7 contienen marcadores
  `[COMPLETAR POR LOS AUTORES: ...]`/`[COMPLETAR POR LOS AUTORES: DOI de Zenodo]`
  que deben sustituirse antes del envío final.

## 10. Referencias

- Se reformatean las **21 referencias** en estilo IEEE, con numeración
  automática entre corchetes `[1]`–`[21]` y orden de primera aparición en el
  texto.
- Se verifican y corrigen autores, títulos, revistas/libros, volúmenes,
  números, páginas, años y DOI de las referencias.
- Se resuelve el DOI duplicado de Kolat et al. (10.3390/su15043479).
- Se sustituyen las referencias no verificables [14]–[16] de la versión
  anterior por trabajos reales y verificados:
  - F. Rasheed et al., *IEEE Access*, 2020.
  - T. Ma et al., «AGRCNet», *Neural Computing and Applications*, 2023.
  - R. Bokade et al., *IEEE Access*, 2023.
- Se conservan como [20] y [21] los trabajos de sumo-rl y True Online TD.
- La autocita [19] se actualiza del estado «Aceptado para publicación» a su
  versión publicada: «Gestión semafórica basada en aprendizaje por refuerzo:
  Q-Learning y SARSA», `Prospectiva`, vol. 24, no. 2, 2026, DOI
  `10.15665/q4jsbg56`, disponible en
  `https://ojs.uac.edu.co/index.php/prospectiva/article/view/3868` (el PDF
  publicado no numera páginas, por lo que no se indica rango de páginas). Se
  incluyen los nombres completos de los autores de la publicación (J. J.
  Vergara Cartagena, L. A. Duran Raudales y J. P. Hoyos Sánchez, en el orden de
  la versión publicada en PDF).
- Se remapean todas las citas del cuerpo al nuevo orden IEEE y se revisa que
  no queden referencias sin citar ni citas huérfanas.

## 11. Correcciones editoriales, tipográficas y de estilo

- Se corrigen espaciado y puntuación de citas, «sumatoria del», «diferencia de
  tiempo», «las Figuras 12–14», mayúsculas iniciales, formato de títulos y
  epígrafes, y unidades (veh·s, s, m/s, veh).
- Se unifica «PettingZoo», «API estándar», «hiperparámetros», «sumo-rl» y
  «True Online SARSA(λ)».
- Se eliminan párrafos vacíos de separación innecesarios y se homogeneiza el
  formato de figuras y tablas.
- Se revisan los estilos de los encabezados y el índice.

## 12. Archivos generados y verificación

- `manuscrito_9639_revisado.docx`: manuscrito revisado sin resaltados, con el
  bloque de autoría, filiaciones, ORCID y correo de la versión fuente.
- `manuscrito_9639_revisado_cambios_resaltados.docx`: manuscrito revisado con
  párrafos, celdas y referencias nuevos o modificados resaltados en amarillo
  respecto de la versión enviada; la Tabla 2 aparece resaltada y la Tabla 1
  solo en las celdas corregidas. Sin cambios controlados `w:ins`/`w:del`.
  (Copia local fuera de Git.)
- `carta_respuesta_revisores_9639.docx`: carta de respuesta punto por punto al comité
  editorial.
- `herramientas/generar_manuscrito_9639.py` y `herramientas/generar_carta_respuesta_9639.py` (carpeta local no incluida en Git): scripts
  reproducibles de generación (requieren las versiones previas conservadas en
  `DOCUMENTO/versiones_anteriores/`, no incluidas en Git).
- `zenodo/` (carpeta local no incluida en Git): borrador del paquete de datos y metadatos para Zenodo
  (`README.md`, `metadata_zenodo.json`, `CITATION.cff`, plantilla de licencia y
  `preparar_paquete.py`, que genera la copia saneada y su
  `MANIFEST_SHA256.csv`).
- Verificaciones realizadas sobre la versión final:
  - Resumen 248 palabras y Abstract 246 palabras, con cinco apartados cada uno.
  - 14 figuras y 2 tablas; todas las referencias a figuras coinciden con los
    epígrafes (Figuras 1–14).
  - 21 referencias en formato IEEE con numeración `[1]`–`[21]`.
  - Copia limpia sin resaltados; copia resaltada con los cambios esperados.
  - Bloque de autoría, filiaciones, ORCID y correo conservado; sin cambios en
    los archivos originales.

## 13. Pendientes a cargo de los autores

1. Sustituir los marcadores de las secciones 6.1–6.4 (financiación, conflicto
   de intereses, CRediT y uso de IA) por la información definitiva.
2. Crear el depósito Zenodo, obtener el DOI/URL y sustituir los marcadores de
   la Sección 7; completar el paquete con los datos y metadatos definitivos.
3. Confirmar la licencia del depósito (el borrador recomienda MIT para código
   y CC BY 4.0 para datos/figuras, a elección de los autores).
