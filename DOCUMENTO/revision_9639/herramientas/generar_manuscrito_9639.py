# -*- coding: utf-8 -*-
"""Genera las versiones revisadas (anónima y con cambios resaltados) del
manuscrito 9639 a partir de
DOCUMENTO/versiones_anteriores/03_manuscrito_revisado_antes_revision_9639.docx.

Uso (desde la raíz de MARL-Unificado):
    python DOCUMENTO/revision_9639/herramientas/generar_manuscrito_9639.py
"""
from __future__ import annotations

import copy
import re
from pathlib import Path

import docx
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parents[3]
SRC = (
    ROOT
    / "DOCUMENTO"
    / "versiones_anteriores"
    / "03_manuscrito_revisado_antes_revision_9639.docx"
)
ORIG = (
    ROOT
    / "DOCUMENTO"
    / "versiones_anteriores"
    / "00_manuscrito_original_enviado.docx"
)
OUT_DIR = ROOT / "DOCUMENTO" / "revision_9639"
OUT_DIR.mkdir(parents=True, exist_ok=True)

CLEAN = OUT_DIR / "manuscrito_9639_revisado_anonimo.docx"
HIGHLIGHT = OUT_DIR / "manuscrito_9639_revisado_anonimo_cambios_resaltados.docx"


def add_run_like(paragraph, template_run, text):
    run = paragraph.add_run(text)
    if template_run is not None:
        rpr = template_run._r.rPr
        if rpr is not None:
            run._r.insert(0, copy.deepcopy(rpr))
    return run


def clear_content(paragraph):
    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)


def rewrite_paragraph(paragraph, segments):
    """segments: lista de (texto, run_plantilla)."""
    clear_content(paragraph)
    for text, template_run in segments:
        add_run_like(paragraph, template_run, text)
    return paragraph


def insert_after(ref_p, template_p, segments):
    new_el = copy.deepcopy(template_p._p)
    for child in list(new_el):
        if child.tag != qn("w:pPr"):
            new_el.remove(child)
    ref_p._p.addnext(new_el)
    new_p = Paragraph(new_el, ref_p._parent)
    for text, template_run in segments:
        add_run_like(new_p, template_run, text)
    return new_p


def insert_before(ref_p, template_p, segments):
    new_el = copy.deepcopy(template_p._p)
    for child in list(new_el):
        if child.tag != qn("w:pPr"):
            new_el.remove(child)
    ref_p._p.addprevious(new_el)
    new_p = Paragraph(new_el, ref_p._parent)
    for text, template_run in segments:
        add_run_like(new_p, template_run, text)
    return new_p


doc = docx.Document(SRC)
orig_doc = docx.Document(ORIG)
paras = list(doc.paragraphs)

# ---------------------------------------------------------------------------
# 1. Remapear citas en el cuerpo al nuevo orden de aparición (estilo IEEE)
# ---------------------------------------------------------------------------
OLD_TO_NEW = {
    1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 7: 6, 8: 7, 10: 8,
    11: 9, 12: 10, 13: 11, 6: 12, 9: 13,
    14: 14, 15: 15, 16: 16, 17: 17, 18: 18, 19: 19, 20: 20, 21: 21,
}
CIT_RE = re.compile(r"\[(\d+(?:\s*[-,–]\s*\d+)*)\]")


def map_citation_expr(expr):
    nums = []
    for tok in re.split(r"\s*,\s*", expr.strip()):
        rng = re.match(r"^(\d+)\s*[–-]\s*(\d+)$", tok.strip())
        if rng:
            a, b = int(rng.group(1)), int(rng.group(2))
            nums.extend(range(a, b + 1))
        else:
            nums.append(int(tok.strip()))
    mapped = sorted({OLD_TO_NEW[n] for n in nums})
    out = []
    i = 0
    while i < len(mapped):
        j = i
        while j + 1 < len(mapped) and mapped[j + 1] == mapped[j] + 1:
            j += 1
        if j - i >= 2:
            out.append(f"[{mapped[i]}]–[{mapped[j]}]")
        else:
            for k in range(i, j + 1):
                out.append(f"[{mapped[k]}]")
        i = j + 1
    return ", ".join(out)


# Referencias: se reemplazan más abajo. El cuerpo llega hasta el párrafo 207.
for p in paras[:208]:
    for run in p.runs:
        if "[" in run.text:
            run.text = CIT_RE.sub(
                lambda m: map_citation_expr(m.group(1)), run.text
            )

# ---------------------------------------------------------------------------
# 2. Título sugerido por el comité editorial
# ---------------------------------------------------------------------------
TITLE_ES = (
    "Control semafórico centralizado y descentralizado con True Online SARSA(λ): "
    "efecto de la arquitectura y la recompensa en dos intersecciones"
)
TITLE_EN = (
    "Centralized vs. Decentralized Traffic Signal Control with True Online SARSA(λ): "
    "Effect of Architecture and Reward Function in a Two-Intersection Corridor"
)
paras[0].runs[0].text = TITLE_ES
paras[1].runs[0].text = TITLE_EN

# ---------------------------------------------------------------------------
# 3. Resumen y Abstract estructurados (<= 250 palabras, cinco apartados)
# ---------------------------------------------------------------------------
ABSTRACT_ES = {
    "Objetivo: ": (
        "Comparar dos arquitecturas de control semafórico con True Online SARSA(λ) en un "
        "corredor de dos cruces: una centralizada (un agente para ambos semáforos) y "
        "una descentralizada (dos agentes que observan la fase vecina), bajo tres recompensas: "
        "diferencia de espera, presión y su combinación ponderada."
    ),
    "Metodología: ": (
        "Se simularon episodios de 7200 s en SUMO con sumo-rl y TraCI. Los pesos de la "
        "recompensa combinada se calibraron en una malla 11 × 11 (cinco repeticiones) y se "
        "congelaron. Se entrenaron cinco semillas y se evaluaron diez rutas (cinco vistas, "
        "cinco no vistas) con Wilcoxon pareado, Holm y modelos mixtos; se incluyeron cuatro "
        "ciclos fijos y Max-Pressure como controles."
    ),
    "Resultados: ": (
        "Con la recompensa de espera, la arquitectura descentralizada redujo la espera total "
        "un 13,04 % frente a la centralizada (290,49 vs 334,06 veh·s; p = 0,001953; "
        "Holm = 0,0293). Con la recompensa combinada no hubo diferencia (332,18 vs "
        "334,06 veh·s; p = 0,9219); la presión nativa saturó la red en ambas."
    ),
    "Discusión: ": (
        "La ventaja descentralizada dependió de la recompensa y concuerda con el menor "
        "espacio de decisión (cuatro vs dieciséis acciones), aunque el diseño no aísla la "
        "causa. La recompensa combinada no superó a la de espera. Los resultados concuerdan "
        "con estudios multiagente previos y con su relevancia para los ODS 11.2 y 9, aunque "
        "la evidencia se limita a una red sintética de dos cruces."
    ),
    "Conclusiones: ": (
        "La arquitectura adecuada depende de la recompensa; la generalización a corredores "
        "mayores y demandas distintas debe validarse antes de extrapolar el esquema "
        "descentralizado."
    ),
}

ABSTRACT_EN = {
    "Objective: ": (
        "To compare two traffic-signal control architectures using True Online SARSA(λ) on a "
        "two-intersection corridor: a centralized architecture (one agent managing both "
        "signals) and a decentralized one (two agents observing the neighbor phase), under "
        "three rewards: waiting-time difference, pressure and their weighted combination."
    ),
    "Methodology: ": (
        "Episodes of 7200 s were simulated in SUMO with sumo-rl and TraCI. Combined-reward "
        "weights were calibrated on an 11 × 11 grid (five repetitions) and frozen. Five seeds "
        "per configuration were trained and evaluated on ten routes (five seen, five unseen) "
        "using paired route-level Wilcoxon tests, Holm correction and mixed models; four "
        "fixed-cycle baselines and Max-Pressure were controls."
    ),
    "Results: ": (
        "With the waiting-time difference reward, the decentralized architecture reduced "
        "total waiting time by 13.04% relative to the centralized one (290.49 vs "
        "334.06 veh·s; p = 0.001953; Holm = 0.0293). With the combined reward, no difference "
        "was detected (332.18 vs 334.06 veh·s; p = 0.9219); the native pressure reward "
        "saturated the network under both architectures."
    ),
    "Discussion: ": (
        "The decentralized advantage depended on the reward and is consistent with the "
        "smaller decision space (four vs sixteen actions), although the design does not "
        "isolate the cause. The combined reward did not outperform waiting-time difference. "
        "These results agree with previous multi-agent studies and with their potential "
        "relevance to SDGs 11.2 and 9, although the evidence is limited to a synthetic "
        "two-intersection network."
    ),
    "Conclusions: ": (
        "The most suitable architecture depends on the reward function; generalization to "
        "larger corridors and other demand patterns must be validated before extrapolating "
        "the decentralized scheme."
    ),
}


def abstract_words(abstract):
    return len(" ".join(k + v for k, v in abstract.items()).split())


assert abstract_words(ABSTRACT_ES) <= 250, abstract_words(ABSTRACT_ES)
assert abstract_words(ABSTRACT_EN) <= 250, abstract_words(ABSTRACT_EN)


def write_abstract(start_p, abstract, body_template_run, label_template_run):
    keys = list(abstract.keys())
    # El primer apartado ya existe en start_p; los dos siguientes usan los
    # párrafos existentes 2 y 3 (más adelante se insertan los dos restantes).
    p0, p1, p2 = start_p
    rewrite_paragraph(p0, [(keys[0], label_template_run), (abstract[keys[0]], body_template_run)])
    rewrite_paragraph(p1, [(keys[1], label_template_run), (abstract[keys[1]], body_template_run)])
    d = rewrite_paragraph(p2, [(keys[2], label_template_run), (abstract[keys[2]], body_template_run)])
    # Insertar Discusión y Conclusiones después del tercer párrafo.
    new_disc = insert_after(d, paras[200], [])
    add_run_like(new_disc, label_template_run, keys[3])
    add_run_like(new_disc, body_template_run, abstract[keys[3]])
    new_conc = insert_after(new_disc, paras[200], [])
    add_run_like(new_conc, label_template_run, keys[4])
    add_run_like(new_conc, body_template_run, abstract[keys[4]])
    return new_disc, new_conc


# --- Resumen en español: párrafos 11, 12 y 13 ---
es_label = paras[11].runs[0]
es_body = paras[11].runs[1]
write_abstract([paras[11], paras[12], paras[13]], ABSTRACT_ES, es_body, es_label)

# --- Abstract en inglés: párrafos 16, 18 y 20 ---
en_label = paras[16].runs[0]
en_body = paras[16].runs[1]
write_abstract([paras[16], paras[18], paras[20]], ABSTRACT_EN, en_body, en_label)

# Eliminar los dos párrafos vacíos que separaban Resultados y Metodología en el
# abstract original en inglés, para mantener un formato homogéneo con el Resumen.
for idx in (17, 19):
    el = paras[idx]._p
    if el.getparent() is not None:
        el.getparent().remove(el)

# ---------------------------------------------------------------------------
# 4. Introducción: encuadre comparativo
# ---------------------------------------------------------------------------
INTRO_P45 = (
    "En este contexto, el presente trabajo compara dos arquitecturas de control semafórico "
    "basadas en True Online SARSA(λ) con funciones base de Fourier sobre un corredor de dos "
    "intersecciones: una centralizada, en la que un único agente gestiona ambos semáforos, y "
    "una descentralizada, en la que dos agentes independientes comparten la fase del semáforo "
    "vecino. El estudio evalúa el efecto de tres funciones de recompensa —diferencia de tiempo "
    "de espera, presión vehicular y una combinación lineal ponderada de ambas— sobre el "
    "desempeño del flujo vehicular y la generalización a rutas no vistas. Para ello se emplea "
    "el simulador microscópico SUMO junto con la interfaz TraCI y la librería sumo-rl, y se "
    "reportan la espera total del sistema, el número de vehículos detenidos, la espera media "
    "por vehículo y la velocidad media, además de la comparación con ciclos fijos y "
    "Max-Pressure. El objetivo no es validar una única arquitectura, sino caracterizar en qué "
    "condiciones la descentralización y la formulación de la recompensa aportan ventajas bajo "
    "un protocolo experimental reproducible."
)
rewrite_paragraph(paras[45], [(INTRO_P45, paras[45].runs[0])])

# ---------------------------------------------------------------------------
# 5. Metodología: anonimato de autocita y descripción fiel de la observación
# ---------------------------------------------------------------------------
P60 = (
    "Como continuación de un estudio previo ya publicado [19], este trabajo compara dos "
    "arquitecturas de control semafórico con aprendizaje por refuerzo: una centralizada, en "
    "la que un único agente gestiona ambas intersecciones, y una descentralizada, en la que "
    "dos agentes independientes comparten la fase activa del semáforo vecino. En ambas se "
    "evalúan tres funciones de recompensa: la diferencia de tiempo de espera, la presión "
    "vehicular y una combinación lineal ponderada de las dos anteriores. El diseño "
    "experimental se implementó en SUMO con la librería sumo-rl y el protocolo TraCI. El "
    "procedimiento comprende tres etapas: (i) la calibración, realizada una sola vez, de "
    "los pesos de la recompensa combinada; (ii) el entrenamiento de cada configuración con "
    "cinco semillas; y (iii) la evaluación de los modelos en diez rutas de tráfico, cinco de "
    "ellas utilizadas durante el entrenamiento y cinco no vistas. El análisis estadístico de "
    "las diferencias observadas se describe en la Sección 2.6."
)
rewrite_paragraph(paras[60], [(P60, paras[60].runs[0])])

P86 = (
    "Para la configuración del agente, los hiperparámetros de entrenamiento se seleccionaron "
    "con base en el estudio previo documentado en [19], en el cual se obtuvo como resultado, "
    "mediante pruebas en diferentes escenarios, que la estructura óptima para maximizar el "
    "rendimiento es la detallada en la Tabla 1."
)
rewrite_paragraph(paras[86], [(P86, paras[86].runs[0])])

P91 = (
    "En la arquitectura de control centralizada, un único agente gestiona de forma conjunta "
    "ambos cruces semafóricos. Su vector de observaciones es la concatenación de los vectores "
    "de observación que sumo-rl construye para cada intersección: el indicador one-hot de la "
    "fase verde activa (cuatro componentes), un indicador binario de si ha transcurrido el "
    "tiempo mínimo de verde más el tiempo de amarillo, la densidad de vehículos y la cola de "
    "vehículos en cada carril de acceso. Conviene precisar que sumo-rl calcula la densidad y "
    "la cola normalizadas en [0, 1] a partir del número de vehículos y del número de vehículos "
    "detenidos en cada carril, respectivamente, y que la observación no incluye explícitamente "
    "tiempos de espera ni el número absoluto de vehículos detenidos; esas variables se emplean "
    "para calcular las recompensas y las métricas de evaluación. En cada paso discreto de "
    "tiempo, el agente procesa esta observación conjunta y emite una acción que determina "
    "simultáneamente la fase de cada intersección; como cada semáforo tiene cuatro fases "
    "verdes válidas, el espacio de acciones conjuntas comprende 4 × 4 = 16 acciones discretas. "
    "El proceso de optimización está guiado por una única recompensa global que se obtiene "
    "sumando las recompensas locales de ambas intersecciones. Esta suma es directa para las "
    "recompensas lineales empleadas (diferencia de tiempo de espera y presión) y permite que "
    "un único agente optimice la suma escalar del rendimiento del corredor, es decir, el "
    "objetivo global del sistema, en lugar de favorecer un cruce sobre el otro. La unificación "
    "de los vectores de información incrementa la dimensionalidad del estado y exige una mayor "
    "capacidad de generalización al vector de pesos de la base de Fourier para alcanzar la "
    "convergencia durante el entrenamiento."
)
rewrite_paragraph(paras[91], [(P91, paras[91].runs[0])])

P96 = (
    "Para mitigar la complejidad computacional derivada del enfoque global, se diseñó una "
    "arquitectura descentralizada con dos agentes autónomos que operan de forma simultánea e "
    "implementan un mecanismo básico de compartición de estado. La observación de cada agente "
    "no es puramente local: concatenado a su propio vector de sumo-rl —indicador one-hot de la "
    "fase verde activa, indicador del tiempo mínimo de verde más el amarillo, densidad de "
    "carriles y cola de carriles— recibe el vector one-hot de la fase activa del semáforo "
    "vecino (la porción de fase de la observación del vecino). A diferencia del modelo "
    "centralizado, cada agente conserva la independencia en la toma de decisiones y elige una "
    "acción que modifica únicamente las cuatro fases de su semáforo local, de modo que el "
    "espacio de búsqueda se reduce a cuatro acciones por controlador. La retroalimentación "
    "también es local: la recompensa de cada agente se calcula a partir de la observación de su "
    "propia intersección (por ejemplo, la variación de la espera o la presión local) y no se "
    "suma entre agentes. Al incluir la fase activa del nodo adyacente, cada agente dispone de "
    "una señal de contexto sobre la coordinación del corredor; sin embargo, esta información "
    "es mínima y no elimina por completo la no estacionariedad del entorno multiagente."
)
rewrite_paragraph(paras[96], [(P96, paras[96].runs[0])])

# ---------------------------------------------------------------------------
# 6. Criterio de pesos w1/w2 (párrafo con ecuaciones OMML: editar solo runs)
# ---------------------------------------------------------------------------
P125_R0 = (
    "Donde w1 y w2 son los coeficientes que ponderan cada componente de la recompensa "
    "combinada. El criterio de selección del rango buscó compensar el desbalance de escalas "
    "entre ambas variables: mientras que "
)
P125_R1 = (
    " (calculada como el cambio del tiempo de espera acumulado dividido por 100, tal como la "
    "implementa sumo-rl) toma valores decimales pequeños, la presión P se cuenta en vehículos "
    "y alcanza magnitudes enteras mayores. Para evitar que la presión dominara por completo la "
    "señal y anulara el efecto del tiempo de espera, se fijó w1 como entero en {0, ..., 10} y "
    "w2 en el intervalo [0.0, 1.0] con paso 0.1. La malla resultante (11 × 11) se evaluó en la "
    "calibración descrita en la Sección 2.5; este criterio cualitativo de equilibrio de escalas, "
    "junto con la búsqueda sobre una sola ruta de entrenamiento, se retoma en las Limitaciones."
)
paras[125].runs[0].text = P125_R0
paras[125].runs[1].text = P125_R1

P126 = (
    "En la implementación, la recompensa combinada se calcula en cada paso como "
    "r = w1·ΔW − w2·(N_sal − N_ent), donde N_ent y N_sal son el número de vehículos en "
    "los carriles de entrada y de salida de la intersección. Al sustituir la definición "
    "P = N_ent − N_sal, la expresión equivale a r = w1·ΔW + w2·P. El término de presión "
    "entra, por tanto, con signo positivo sobre P, es decir, con signo opuesto al de la "
    "recompensa de presión individual de sumo-rl de la Sección 2.4.2. Esta diferencia de "
    "signo es una limitación de diseño de la formulación combinada: como señal escalar, "
    "+w2·P recompensa acumular vehículos en los accesos, aunque el peso reducido "
    "(w2 ≤ 1) y el término ΔW amortiguan el efecto. La formulación se conserva tal como "
    "fue implementada para que las comparaciones correspondan al protocolo preespecificado."
)
rewrite_paragraph(paras[126], [(P126, paras[126].runs[0])])

# Calibración: aclarar anonimato del equipo de cómputo y mantener 5 repeticiones
P130 = (
    "La calibración buscó compensar el desbalance de magnitudes entre los dos componentes de "
    "la recompensa combinada. Se recorrió una malla de 11 × 11 combinaciones —w1 entero de 0 a "
    "10 y w2 en pasos de 0.1 de 0.0 a 1.0— con cinco repeticiones por combinación y por "
    "arquitectura, es decir, 605 corridas para la arquitectura centralizada y 605 para la "
    "descentralizada, 1210 en total. Todas las corridas mantuvieron fijos los hiperparámetros "
    "de la Tabla 1 y se ejecutaron sobre la ruta de entrenamiento (semilla 42) durante 7200 s; "
    "el barrido completo se ejecutó en un equipo de cómputo institucional y requirió "
    "aproximadamente una semana de cómputo. Para cada par (w1, w2) se registró la media del "
    "tiempo de espera total y se seleccionó el par con el menor valor. Los pesos resultantes "
    "se congelaron: (w1, w2) = (3.0, 0.0) para la arquitectura centralizada y (6.0, 0.3) para "
    "la descentralizada, y se mantuvieron sin cambios durante el entrenamiento y la evaluación."
)
rewrite_paragraph(paras[130], [(P130, paras[130].runs[0])])

# ---------------------------------------------------------------------------
# 7. Calibración en Resultados (3.1.1 y 3.2.1): conservar las superficies de
#    respuesta (Figuras 6 y 9) y sus resultados; únicamente se precisa que la
#    selección corresponde al mínimo de la malla evaluada.
# ---------------------------------------------------------------------------
P144 = (
    "Para la arquitectura centralizada, el espacio de búsqueda de los pesos se analizó "
    "mediante la superficie de respuesta tridimensional mostrada en la Figura 6, orientada "
    "a minimizar el tiempo de espera en la red. La respuesta del sistema exhibe una "
    "naturaleza no lineal con múltiples mínimos locales, atribuible a la naturaleza "
    "oscilatoria de la aproximación de funciones implementada. El menor valor medio de "
    "espera observado en la malla se obtuvo para w1 = 3.0 y w2 = 0.0, punto que se adoptó "
    "como configuración de la arquitectura centralizada; en esa región, las tonalidades "
    "azules del mapa de calor indican una espera media por debajo de los 450 s. Esta "
    "selección corresponde al mínimo de la malla evaluada y no necesariamente a un óptimo "
    "global del espacio continuo de pesos."
)
rewrite_paragraph(paras[144], [(P144, paras[144].runs[0])])

P162 = (
    "Para la arquitectura descentralizada, la superficie de optimización de la Figura 9 "
    "muestra un valle pronunciado en torno a w1 = 6.0 y w2 = 0.3, con valores de espera "
    "media aproximadamente entre 320 y 330 s (tonalidad azul oscuro). Este par se adoptó "
    "como configuración descentralizada y se mantuvo fijo en el entrenamiento y la "
    "evaluación. La sensibilidad observada al variar los pesos confirma que la calibración "
    "condiciona el desempeño."
)
rewrite_paragraph(paras[162], [(P162, paras[162].runs[0])])

# ---------------------------------------------------------------------------
# 8. Insertar Discusión (4) antes de Conclusiones, y Declaraciones (6)
# ---------------------------------------------------------------------------
body_tpl = paras[200]      # párrafo normal justificado
h1_tpl = paras[199]        # Heading 1
h2_tpl = paras[203]        # Heading 2


def heading_like(ref_p, template_p, text, before=True):
    tr = template_p.runs[0]
    if before:
        return insert_before(ref_p, template_p, [(text, tr)])
    return insert_after(ref_p, template_p, [(text, tr)])


def body_like(ref_p, text, after=True):
    tr = body_tpl.runs[0]
    if after:
        return insert_after(ref_p, body_tpl, [(text, tr)])
    return insert_before(ref_p, body_tpl, [(text, tr)])


DISCUSSION = [
    (
        "Los resultados principales se pueden resumir en tres hallazgos. Primero, con la "
        "recompensa de diferencia de tiempo de espera (ΔW), la arquitectura descentralizada "
        "superó a la centralizada en la métrica primaria (290,49 frente a 334,06 veh·s; "
        "reducción del 13,04 %; Wilcoxon pareado p = 0,001953; Holm = 0,0293), con las diez "
        "diferencias pareadas por ruta a favor de la descentralizada (rango-biserial = −1,000). "
        "Segundo, con la recompensa combinada no se detectó diferencia entre arquitecturas "
        "(332,18 frente a 334,06 veh·s; p = 0,9219), y en la arquitectura centralizada la "
        "combinación coincidió con ΔW porque w2 = 0. Tercero, la recompensa nativa de presión "
        "de sumo-rl produjo saturación de la red en ambas arquitecturas (213.924,84 y "
        "487.616,69 veh·s), por lo que debe interpretarse como un resultado negativo "
        "reproducible y no como una alternativa viable de control en este escenario."
    ),
    (
        "La ventaja de la arquitectura descentralizada con ΔW es consistente con el tamaño del "
        "espacio de decisión y con la literatura multiagente. En la arquitectura centralizada, "
        "el agente debe elegir entre 16 acciones conjuntas y operar sobre un estado de mayor "
        "dimensión, mientras que cada agente descentralizado elige entre cuatro acciones y "
        "recibe únicamente la fase activa del vecino como contexto. Con los mismos "
        "hiperparámetros y sin mecanismos adicionales de comunicación, la descentralización "
        "reduce la complejidad de la tarea de aproximación de valores. Esta interpretación "
        "concuerda con revisiones y estudios comparativos que reportan beneficios de la "
        "coordinación y de los esquemas multiagente frente a enfoques independientes o de "
        "agente único [14], [17], [18], aunque las magnitudes no son directamente comparables "
        "porque difieren la red, el algoritmo y la demanda. El diseño no permite aislar el "
        "efecto del número de agentes de otros factores (dimensionalidad del estado, tamaño del "
        "vector de pesos y no estacionariedad), como se reconoce en las limitaciones."
    ),
    (
        "El resultado de la recompensa combinada requiere una lectura cuidadosa. En la "
        "arquitectura descentralizada, la formulación combinada obtuvo una espera 14,35 % mayor "
        "que ΔW (332,18 frente a 290,49 veh·s; Wilcoxon pareado p = 0,001953; Holm = 0,0293). "
        "La calibración se realizó con cinco repeticiones por combinación y por arquitectura "
        "sobre la ruta de entrenamiento (semilla 42), de modo que los pesos seleccionados pueden "
        "reflejar las particularidades de esa ruta y no un compromiso óptimo para otras "
        "demandas. Además, el término de presión de la recompensa combinada entra con signo "
        "positivo sobre P = N_ent − N_sal, opuesto al signo de la recompensa nativa de presión "
        "de sumo-rl (N_sal − N_ent); esta diferencia de signo y de escala entre ambas señales "
        "debe considerarse al comparar los resultados. En conjunto, la evidencia no respalda que "
        "añadir presión a ΔW mejore el desempeño en este corredor, y sugiere que la calibración "
        "de pesos es una fuente de variabilidad y no una ventaja automática."
    ),
    (
        "Desde el punto de vista estadístico, la prueba primaria pareada por ruta y el control "
        "de Holm sostienen la diferencia entre arquitecturas con ΔW y entre ΔW y la combinación "
        "en la arquitectura descentralizada (Holm = 0,0293). En cambio, las comparaciones con "
        "Max-Pressure arrojaron p = 0,001953 sin corregir pero Holm = 0,05859 dentro de la "
        "familia de 30 comparaciones, por lo que no se afirma significancia tras la corrección "
        "múltiple; aun así, las métricas descriptivas sitúan a ΔW y a Max-Pressure en un régimen "
        "fluido y a la recompensa de presión en saturación (Tabla 2). Las rutas no vistas "
        "mostraron el mismo patrón que las vistas: en la arquitectura descentralizada con ΔW, "
        "la espera media fue 281,17 veh·s en las no vistas frente a 299,81 veh·s en las vistas "
        "(−6,22 %) y la ventaja descentralizada se mantuvo (281,17 frente a 329,22 veh·s; "
        "−14,60 %; p = 0,0625, el mínimo posible con cinco rutas), aunque sin significancia "
        "tras la corrección. Esto sugiere que la ventaja observada no se limita a las rutas de "
        "entrenamiento; sin embargo, las cinco semillas de entrenamiento limitan la potencia de "
        "los análisis al nivel de semilla y esta generalización debe confirmarse en otros "
        "escenarios."
    ),
    (
        "Para el diseño de políticas públicas de movilidad, estos resultados implican que la "
        "arquitectura descentralizada puede ser una alternativa atractiva cuando la señal de "
        "recompensa está bien alineada con el objetivo de reducir la espera (ΔW) y cuando se "
        "dispone de sensores en los accesos para calcular densidad y cola. La solución es "
        "ligera (un agente por intersección con cuatro acciones y una observación vectorial de "
        "baja dimensión) y puede implementarse sobre infraestructura de control semafórico "
        "existente mediante herramientas abiertas como SUMO, TraCI y sumo-rl. No obstante, la "
        "descentralización no garantiza por sí sola un mejor desempeño con cualquier recompensa "
        "y requiere calibración y validación antes de su despliegue en corredores reales."
    ),
]

ODS = [
    (
        "Los resultados conectan con la Agenda 2030 de las Naciones Unidas. El ODS 11 (Ciudades "
        "y comunidades sostenibles), Meta 11.2, busca proporcionar acceso a sistemas de "
        "transporte seguros, asequibles, accesibles y sostenibles para todas las personas, "
        "mejorando la seguridad vial y la calidad del servicio. La reducción de la espera total "
        "y de los vehículos detenidos es un indicador directo de la calidad del servicio "
        "percibida y del tiempo perdido en congestión; aunque este estudio no midió emisiones "
        "ni siniestralidad, la menor detención y la operación en régimen fluido con ΔW y "
        "Max-Pressure son compatibles con una movilidad más sostenible y con la reducción de "
        "emisiones por ralentí, que debería cuantificarse en trabajos futuros. La comparación "
        "entre alternativas también aporta evidencia para la gestión de corredores urbanos "
        "existentes, relevante para la Meta 11.2 en ciudades intermedias."
    ),
    (
        "En relación con el ODS 9 (Industria, innovación e infraestructura), Metas 9.1 y 9.4, el "
        "estudio ilustra cómo algoritmos de aprendizaje por refuerzo ligeros y librerías "
        "abiertas pueden mejorar la gestión de infraestructura de transporte existente sin "
        "renovaciones costosas, promoviendo una innovación accesible y el uso eficiente de los "
        "recursos. Los resultados muestran además que la innovación algorítmica debe acompañarse "
        "de protocolos de calibración y de evaluación estadística rigurosos para evitar "
        "conclusiones optimistas; el vínculo con el ODS 9 es, por tanto, potencial y requiere "
        "validación en redes reales de mayor escala y con mediciones ambientales y de seguridad."
    ),
]

# Insertar Discusión antes de "4. Conclusiones" (paras[199])
disc_h = heading_like(paras[199], h1_tpl, "4. Discusión", before=True)
last = disc_h
for text in DISCUSSION:
    last = body_like(last, text)
ods_h = heading_like(paras[199], h2_tpl, "4.1 Implicaciones para los Objetivos de Desarrollo Sostenible", before=True)
# Nos aseguramos de que 4.1 quede después de los párrafos de Discusión y antes de Conclusiones.
# heading_like lo insertó justo antes de Conclusiones, que es la posición correcta.
last = ods_h
for text in ODS:
    last = body_like(last, text)

# Renumerar Conclusiones y Limitaciones
rewrite_paragraph(paras[199], [("5. Conclusiones", paras[199].runs[0])])
rewrite_paragraph(paras[203], [("5.1 Limitaciones", paras[203].runs[0])])

# Ampliar Limitaciones
P204 = (
    "Este estudio tiene varias limitaciones. La red analizada consta de dos intersecciones, por "
    "lo que las conclusiones no se extienden directamente a corredores o redes mayores. La "
    "comparación entre arquitecturas no aísla la causa de las diferencias observadas: además "
    "del número de agentes, cambian la dimensionalidad del estado, el número de acciones y el "
    "tamaño del vector de pesos, y ambas arquitecturas se entrenaron con los mismos "
    "hiperparámetros. La calibración de los pesos de la recompensa combinada se realizó con "
    "cinco repeticiones por combinación sobre una única ruta de entrenamiento (semilla 42), "
    "por lo que los pesos seleccionados pueden no ser óptimos en otros regímenes de demanda; "
    "en la arquitectura centralizada, w2 = 0 hizo que la recompensa combinada coincidiera "
    "con ΔW. La "
    "demanda se genera de forma sintética con un único patrón de inserción, de modo que los "
    "resultados corresponden a ese régimen de tráfico. Las métricas nativas por paso no "
    "contabilizan a los vehículos que no llegan a entrar en la red; por tanto, la espera "
    "reportada caracteriza a los vehículos presentes en el sistema y no constituye un retardo "
    "por viaje ni una cota de la demanda insatisfecha. No se midieron emisiones, consumo de "
    "combustible ni siniestralidad, por lo que la vinculación con los ODS es potencial. La "
    "recompensa nativa de presión de sumo-rl produjo saturación de la red en las dos "
    "arquitecturas; se reporta como resultado negativo reproducible y no como evidencia en "
    "contra del aprendizaje por refuerzo. Finalmente, el número de semillas de entrenamiento "
    "(cinco) limita la potencia de los análisis al nivel de semilla y la generalización a otros "
    "escenarios requiere evidencia adicional."
)
rewrite_paragraph(paras[204], [(P204, paras[204].runs[0])])

# Renumerar y reescribir Disponibilidad
rewrite_paragraph(paras[205], [("7. Disponibilidad del código y los datos", paras[205].runs[0])])
P206 = (
    "El código de entrenamiento y evaluación, las rutas de tráfico, los archivos de "
    "configuración, los resultados completos en CSV, los modelos entrenados y las tablas y "
    "figuras del análisis están disponibles en Zenodo (DOI: [COMPLETAR POR LOS AUTORES: DOI "
    "de Zenodo]; URL: [COMPLETAR POR LOS AUTORES: URL de Zenodo]). Durante la revisión por "
    "pares, este material se pondrá a disposición de los revisores a través del sistema "
    "editorial. Los experimentos se realizaron con Python 3.10, SUMO 1.29 y la librería "
    "sumo-rl; los hiperparámetros y los pesos de la recompensa combinada se detallan en las "
    "Secciones 2.3 y 2.5."
)
rewrite_paragraph(paras[206], [(P206, paras[206].runs[0])])

# ---------------------------------------------------------------------------
# 9. Declaraciones (sección 6), insertada antes de Disponibilidad (paras[205])
# ---------------------------------------------------------------------------
dec_h = heading_like(paras[205], h1_tpl, "6. Declaraciones", before=True)


def insert_chain_before(anchor, template_p, items):
    """items: lista de (tipo, texto, plantilla_ref). Inserta en orden antes de anchor."""
    for kind, text in items:
        if kind == "h2":
            insert_before(anchor, h2_tpl, [(text, h2_tpl.runs[0])])
        else:
            insert_before(anchor, body_tpl, [(text, body_tpl.runs[0])])


insert_chain_before(
    paras[205],
    body_tpl,
    [
        ("h2", "6.1 Financiación"),
        (
            "body",
            "[COMPLETAR POR LOS AUTORES: indicar las entidades financiadoras y el número de "
            "proyecto, o declarar: «Los autores no recibieron financiación específica para este "
            "trabajo».]",
        ),
        ("h2", "6.2 Conflicto de intereses"),
        (
            "body",
            "[COMPLETAR POR LOS AUTORES: declarar si existe conflicto de intereses o indicar: "
            "«Los autores declaran no tener conflictos de intereses».]",
        ),
        ("h2", "6.3 Contribuciones de los autores (CRediT)"),
        (
            "body",
            "[COMPLETAR POR LOS AUTORES: asignar los roles CRediT por autor, por ejemplo: "
            "Conceptualización (A1, A2); Metodología (A1, A3); Software (A1, A2); Validación "
            "(A2); Análisis formal (A1, A3); Investigación (A1, A2); Redacción—borrador "
            "original (A1); Redacción—revisión y edición (A2, A3); Visualización (A1); "
            "Supervisión (A3); Administración del proyecto (A3); Adquisición de financiación "
            "(A3). Sustituir A1, A2 y A3 por las iniciales o nombres en la versión final.]",
        ),
        ("h2", "6.4 Uso de inteligencia artificial"),
        (
            "body",
            "[COMPLETAR POR LOS AUTORES: declarar el uso de herramientas de inteligencia "
            "artificial generativa (nombre de la herramienta y tareas) o indicar que no se "
            "utilizaron.]",
        ),
    ],
)

# ---------------------------------------------------------------------------
# 10. Índice: actualizar entradas de secciones 1 a 7
# ---------------------------------------------------------------------------
# Nivel 1: Introducción / Estado del arte / Conclusiones / Disponibilidad
rewrite_paragraph(paras[24], [("1. Introducción", paras[24].runs[0])])
rewrite_paragraph(paras[25], [("1.1 Estado del arte", paras[25].runs[0])])
rewrite_paragraph(paras[37], [("4. Discusión", paras[37].runs[0])])
rewrite_paragraph(paras[38], [("5. Conclusiones", paras[38].runs[0])])
rewrite_paragraph(paras[39], [("7. Disponibilidad del código y los datos", paras[39].runs[0])])

# Nivel 2: usar como plantilla una entrada ya sangrada (2.1 Simulador SUMO)
toc_h1_tpl = paras[37]
toc_h2_tpl = paras[27]
insert_after(
    paras[37],
    toc_h2_tpl,
    [("4.1 Implicaciones para los Objetivos de Desarrollo Sostenible", toc_h2_tpl.runs[0])],
)
after38 = insert_after(
    paras[38], toc_h2_tpl, [("5.1 Limitaciones", toc_h2_tpl.runs[0])]
)
insert_after(after38, toc_h1_tpl, [("6. Declaraciones", toc_h1_tpl.runs[0])])

# Encabezados del cuerpo: numeración coherente con el índice
rewrite_paragraph(paras[41], [("1. Introducción", paras[41].runs[0])])
rewrite_paragraph(paras[46], [("1.1 Estado del arte", paras[46].runs[0])])
# Estado del arte es un apartado de primer nivel lógico (1.1): usar estilo H2
paras[46].style = paras[62].style

# ---------------------------------------------------------------------------
# 10b. Correcciones tipográficas y de estilo en párrafos existentes
# ---------------------------------------------------------------------------
# P43: espacio antes de cita y coma innecesaria
r43 = paras[43].runs[0]
r43.text = re.sub(r"profundas\[", "profundas [", r43.text)
r43.text = r43.text.replace("SUMO, ha facilitado", "SUMO ha facilitado")

# P44: falta un espacio después del punto que sigue a la cita
r44 = paras[44].runs[0]
r44.text = re.sub(r"\]\.Sin\b", "]. Sin", r44.text)

# P76: nombre de PettingZoo, concordancia, conector y posición de la cita
r76 = paras[76].runs[0]
r76.text = r76.text.replace("API estándares", "API estándar")
r76.text = r76.text.replace("Petting Zoo", "PettingZoo")
r76.text = r76.text.replace("Así mismo, la librería", "Asimismo, la librería")
r76.text = r76.text.replace("simulación vehicular. [20]", "simulación vehicular [20].")

# P110: "sumatoria de el" -> "sumatoria del" (el párrafo contiene una ecuación)
for run in paras[110].runs:
    if "sumatoria de el" in run.text:
        run.text = run.text.replace("sumatoria de el", "sumatoria del")

# Correcciones menores de espaciado y mayúsculas en referencias a figuras
for p in paras:
    for run in p.runs:
        if "diferencia de  tiempo" in run.text:
            run.text = run.text.replace("diferencia de  tiempo", "diferencia de tiempo")
        if "las figuras 12–14" in run.text:
            run.text = run.text.replace("las figuras 12–14", "las Figuras 12–14")

# ---------------------------------------------------------------------------
# 11. Referencias IEEE (orden de primera aparición) y anonimato de [19]
# ---------------------------------------------------------------------------
# Cada referencia: lista de segmentos (texto, italica)
REFS = [
    [
        ('M. Noaeen et al., "Reinforcement learning in urban network traffic signal control: '
         'A systematic literature review," ', False),
        ("Expert Syst. Appl.", True),
        (", vol. 199, Art. no. 116830, Aug. 2022, doi: 10.1016/j.eswa.2022.116830.", False),
    ],
    [
        ('H. Wei, G. Zheng, V. Gayah, and Z. Li, "Recent advances in reinforcement learning for '
         'traffic signal control: A survey of models and evaluation," ', False),
        ("ACM SIGKDD Explor. Newsl.", True),
        (", vol. 22, no. 2, pp. 12–18, Dec. 2020, doi: 10.1145/3447556.3447565.", False),
    ],
    [
        ('S. Ghanadbashi and F. Golpayegani, "An ontology-based intelligent traffic signal '
         'control model," in ', False),
        ("Proc. IEEE Int. Intell. Transp. Syst. Conf. (ITSC)", True),
        (", Indianapolis, IN, USA, Sep. 2021, pp. 2554–2561, "
         "doi: 10.1109/ITSC48978.2021.9564962.", False),
    ],
    [
        ('N. D. Jayanto, I. P. Satwika, A. Bayuwindra, R. T. Cahyono, and E. M. Husni, '
         '"Traffic light optimization using SUMO at the Samsat intersection," in ', False),
        ("Proc. 2nd Int. Conf. Smart Technol. Smart Nation (SmartTechCon)", True),
        (", Singapore, Aug. 2023, pp. 1095–1100, "
         "doi: 10.1109/SmartTechCon57526.2023.10391623.", False),
    ],
    [
        ('S. Park, E. Han, S. Park, H. Jeong, and I. Yun, "Deep Q-network-based traffic signal '
         'control models," ', False),
        ("PLoS ONE", True),
        (", vol. 16, no. 9, Art. no. e0256405, Sep. 2021, "
         "doi: 10.1371/journal.pone.0256405.", False),
    ],
    [
        ('I. William, S. Kozhevnikov, M. Sontheimer, and S. Chou, "Enhancing urban traffic '
         'management in Taipei: A reinforcement learning approach," in ', False),
        ("Proc. Smart City Symp. Prague (SCSP)", True),
        (", Prague, Czech Republic, May 2024, pp. 1–6, "
         "doi: 10.1109/SCSP61506.2024.10552687.", False),
    ],
    [
        ('R. Zhang, A. Ishikawa, W. Wang, B. Striner, and O. K. Tonguz, "Using reinforcement '
         'learning with partial vehicle detection for intelligent traffic signal control," ', False),
        ("IEEE Trans. Intell. Transp. Syst.", True),
        (", vol. 22, no. 1, pp. 404–415, Jan. 2021, "
         "doi: 10.1109/TITS.2019.2958859.", False),
    ],
    [
        ('A. Haydari and Y. Yılmaz, "Deep reinforcement learning for intelligent transportation '
         'systems: A survey," ', False),
        ("IEEE Trans. Intell. Transp. Syst.", True),
        (", vol. 23, no. 1, pp. 11–32, Jan. 2022, "
         "doi: 10.1109/TITS.2020.3008612.", False),
    ],
    [
        ('X. Lai, Z. Yang, J. Xie, and Y. Liu, "Reinforcement learning in transportation '
         'research: Frontiers and future directions," ', False),
        ("Multimodal Transp.", True),
        (", vol. 3, no. 4, Art. no. 100164, Dec. 2024, "
         "doi: 10.1016/j.multra.2024.100164.", False),
    ],
    [
        ('A. Saadi, N. Abghour, Z. Chiba, K. Moussaid, and S. Ali, "A survey of reinforcement and '
         'deep reinforcement learning for coordination in intelligent traffic light control," ', False),
        ("J. Big Data", True),
        (", vol. 12, no. 1, Art. no. 84, Apr. 2025, "
         "doi: 10.1186/s40537-025-01104-x.", False),
    ],
    [
        ("S. V. Albrecht, F. Christianos, and L. Schäfer, ", False),
        ("Multi-Agent Reinforcement Learning: Foundations and Modern Approaches", True),
        (". Cambridge, MA, USA: MIT Press, 2024. [Online]. Available: "
         "https://www.marl-book.com", False),
    ],
    [
        ('A. Kekuda, R. Anirudh, and M. Krishnan, "Reinforcement learning based intelligent '
         'traffic signal control using n-step SARSA," in ', False),
        ("Proc. Int. Conf. Artif. Intell. Smart Syst. (ICAIS)", True),
        (", Coimbatore, India, Mar. 2021, pp. 379–384, "
         "doi: 10.1109/ICAIS50930.2021.9395942.", False),
    ],
    [
        ('M. Miletić, E. Ivanjko, M. Gregurić, and K. Kušić, "A review of reinforcement learning '
         'applications in adaptive traffic signal control," ', False),
        ("IET Intell. Transp. Syst.", True),
        (", vol. 16, no. 10, pp. 1269–1285, Oct. 2022, doi: 10.1049/itr2.12208.", False),
    ],
    [
        ('F. Rasheed, K.-L. A. Yau, R. M. Noor, C. Wu, and Y.-C. Low, "Deep reinforcement learning '
         'for traffic signal control: A review," ', False),
        ("IEEE Access", True),
        (", vol. 8, pp. 208016–208044, 2020, doi: 10.1109/ACCESS.2020.3034141.", False),
    ],
    [
        ('T. Ma, K. Peng, H. Rong, and Y. Qian, "AGRCNet: Communicate by attentional graph '
         'relations in multi-agent reinforcement learning for traffic signal control," ', False),
        ("Neural Comput. Appl.", True),
        (", vol. 35, no. 28, pp. 21007–21022, 2023, doi: 10.1007/s00521-023-08875-5.", False),
    ],
    [
        ('R. Bokade, X. Jin, and C. Amato, "Multi-agent reinforcement learning based on '
         'representational communication for large-scale traffic signal control," ', False),
        ("IEEE Access", True),
        (", vol. 11, pp. 47646–47658, 2023, doi: 10.1109/ACCESS.2023.3275883.", False),
    ],
    [
        ('A. Mushtaq, I. U. Haq, M. A. Sarwar, A. Khan, W. Khalil, and M. A. Mughal, '
         '"Multi-agent reinforcement learning for traffic flow management of autonomous '
         'vehicles," ', False),
        ("Sensors", True),
        (", vol. 23, no. 5, Art. no. 2373, Feb. 2023, doi: 10.3390/s23052373.", False),
    ],
    [
        ('M. Kolat, B. Kővári, T. Bécsi, and S. Aradi, "Multi-agent reinforcement learning for '
         'traffic signal control: A cooperative approach," ', False),
        ("Sustainability", True),
        (", vol. 15, no. 4, Art. no. 3479, Feb. 2023, doi: 10.3390/su15043479.", False),
    ],
    [
        ('Anonymous, "Gestión semafórica basada en aprendizaje por refuerzo: Q-Learning y '
         'SARSA," ', False),
        ("Prospectiva", True),
        (", vol. 24, no. 2, 2026, doi: 10.15665/q4jsbg56. [Online]. Available: "
         "https://ojs.uac.edu.co/index.php/prospectiva/article/view/3868", False),
    ],
    [
        ('L. N. Alegre, "SUMO-RL," GitHub repository, 2019. [Online]. Available: '
         'https://github.com/LucasAlegre/sumo-rl (accessed Jul. 15, 2026).', False),
    ],
    [
        ('H. van Seijen, A. R. Mahmood, P. M. Pilarski, M. C. Machado, and R. S. Sutton, '
         '"True online temporal-difference learning," ', False),
        ("J. Mach. Learn. Res.", True),
        (", vol. 17, no. 145, pp. 1–40, 2016. [Online]. Available: "
         "https://www.jmlr.org/papers/v17/15-599.html", False),
    ],
]

assert len(REFS) == 21
ref_tpl = paras[209]

# Formato de las referencias: Times New Roman 11 pt, sin sangría; se conserva el
# estilo del párrafo original y se aplica itálica solo al título de publicación.
for idx in range(21):
    p = paras[209 + idx]
    template_run = p.runs[0]
    clear_content(p)
    for text, italic in REFS[idx]:
        r = add_run_like(p, template_run, text)
        if italic:
            r.italic = True

# ---------------------------------------------------------------------------
# 12. Anonimizar el manuscrito: eliminar bloque de autoría (párrafos 2-9)
# ---------------------------------------------------------------------------
for idx in range(2, 10):
    el = paras[idx]._p
    el.getparent().remove(el)

# Cambiar el formato de numeración de la lista de referencias de "1." a "[1]"
# (IEEE) en la definición de numeración del documento.
numbering = doc.part.numbering_part.element
for num in numbering.findall(qn("w:num")):
    num_id = num.get(qn("w:numId"))
    if num_id != "2":
        continue
    abstract_id = num.find(qn("w:abstractNumId")).get(qn("w:val"))
    for abstract in numbering.findall(qn("w:abstractNum")):
        if abstract.get(qn("w:abstractNumId")) != abstract_id:
            continue
        lvl0 = abstract.find(qn("w:lvl"))
        if lvl0 is not None:
            lvl_text = lvl0.find(qn("w:lvlText"))
            if lvl_text is not None:
                lvl_text.set(qn("w:val"), "[%1]")

# Eliminar relaciones huérfanas de hiperenlaces (ORCID de los autores) e
# imágenes retiradas, para no dejar información de autoría ni figuras antiguas
# dentro del paquete .docx.
from docx.opc.constants import RELATIONSHIP_TYPE as RT

used_rids = set()
for el in doc.element.iter():
    for attr in (qn("r:id"), qn("r:embed"), qn("r:link")):
        val = el.get(attr)
        if val:
            used_rids.add(val)
for rId, rel in list(doc.part.rels.items()):
    if rel.reltype in (RT.IMAGE, RT.HYPERLINK) and rId not in used_rids:
        doc.part.drop_rel(rId)

# Ajustar propiedades del documento
cp = doc.core_properties
cp.author = ""
cp.last_modified_by = ""
cp.comments = ""
cp.title = TITLE_ES
cp.subject = "Manuscrito 9639 - versión revisada anónima"
cp.keywords = "SUMO; TraCI; SARSA; MARL; sumo-rl; control semafórico"
cp.category = ""
cp.identifier = ""

doc.save(CLEAN)

# ---------------------------------------------------------------------------
# 13. Versión con cambios resaltados (respecto del original enviado)
# ---------------------------------------------------------------------------
hl_doc = docx.Document(CLEAN)
orig_texts = {
    re.sub(r"\s+", " ", p.text).strip()
    for p in orig_doc.paragraphs
    if p.text.strip()
}
hl_count = 0
for p in hl_doc.paragraphs:
    norm = re.sub(r"\s+", " ", p.text).strip()
    if norm and norm not in orig_texts:
        for r in p.runs:
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        hl_count += 1

# Tablas: resaltar celdas cuyo texto no aparezca en la tabla original homóloga.
orig_tables = orig_doc.tables
for ti, table in enumerate(hl_doc.tables):
    orig_cells = set()
    if ti < len(orig_tables):
        for row in orig_tables[ti].rows:
            for cell in row.cells:
                orig_cells.add(re.sub(r"\s+", " ", cell.text).strip())
    for row in table.rows:
        for cell in row.cells:
            norm = re.sub(r"\s+", " ", cell.text).strip()
            if norm and norm not in orig_cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.highlight_color = WD_COLOR_INDEX.YELLOW

# Propiedades del documento resaltado
cp = hl_doc.core_properties
cp.author = ""
cp.last_modified_by = ""
cp.comments = ""
cp.title = TITLE_ES + " (cambios resaltados)"
cp.subject = "Manuscrito 9639 - versión revisada anónima con cambios resaltados"
cp.keywords = "SUMO; TraCI; SARSA; MARL; sumo-rl; control semafórico"
cp.identifier = ""
hl_doc.save(HIGHLIGHT)

print("OK")
print("Resumen ES palabras:", abstract_words(ABSTRACT_ES))
print("Abstract EN palabras:", abstract_words(ABSTRACT_EN))
print("Párrafos resaltados (no presentes en el original):", hl_count)
print(CLEAN)
print(HIGHLIGHT)
