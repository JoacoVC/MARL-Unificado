# -*- coding: utf-8 -*-
"""Genera la carta de respuesta punto por punto del manuscrito 9639.

Uso (desde la raíz de MARL-Unificado):
    python DOCUMENTO/revision_9639/herramientas/generar_carta_respuesta_9639.py
"""
from __future__ import annotations

from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "DOCUMENTO" / "revision_9639" / "carta_respuesta_revisores_9639.docx"

doc = docx.Document()

# Márgenes y tipografía
for section in doc.sections:
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(11)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.12

for name, size, color in (("Heading 1", 13, "1F3864"), ("Heading 2", 11, "1F3864")):
    st = styles[name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor.from_string(color)
    st.paragraph_format.space_before = Pt(12)
    st.paragraph_format.space_after = Pt(4)
    st.paragraph_format.keep_with_next = True


def add_page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Manuscrito 9639 — Carta de respuesta a las observaciones del comité editorial · pág. ")
    run.font.size = Pt(8)
    run.font.name = "Times New Roman"
    run.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)


add_page_number_footer(doc.sections[0])


def para(text="", bold=False, italic=False, size=None, align=None, space_after=None):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    return p


def rich_para(segments, align=None, space_after=None, style=None):
    p = doc.add_paragraph(style=style)
    if align is not None:
        p.alignment = align
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    for text, opts in segments:
        r = p.add_run(text)
        r.bold = opts.get("bold", False)
        r.italic = opts.get("italic", False)
        if opts.get("size"):
            r.font.size = Pt(opts["size"])
        if opts.get("color"):
            r.font.color.rgb = RGBColor.from_string(opts["color"])
    return p


def bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
    p.add_run(text)
    return p


def move_heading(p, before_pt=12):
    p.paragraph_format.space_before = Pt(before_pt)


# ---------------------------------------------------------------------------
# Encabezado
# ---------------------------------------------------------------------------
para("MANUSCRITO 9639", bold=True, size=10, align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=0)
para("28 de diciembre de 2026", size=9, align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=14)

h = doc.add_paragraph(style=None)
h.alignment = WD_ALIGN_PARAGRAPH.LEFT
r = h.add_run("Carta de respuesta punto por punto a las observaciones del comité editorial")
r.bold = True
r.font.size = Pt(14)
r.font.color.rgb = RGBColor.from_string("1F3864")
h.paragraph_format.space_after = Pt(4)

rich_para(
    [
        ("Título revisado (español): ", {"bold": True}),
        (
            "Control semafórico centralizado y descentralizado con True Online SARSA(λ): "
            "efecto de la arquitectura y la recompensa en dos intersecciones",
            {},
        ),
    ],
    space_after=2,
)
rich_para(
    [
        ("Título revisado (inglés): ", {"bold": True}),
        (
            "Centralized vs. Decentralized Traffic Signal Control with True Online SARSA(λ): "
            "Effect of Architecture and Reward Function in a Two-Intersection Corridor",
            {},
        ),
    ],
    space_after=8,
)

rich_para(
    [
        ("Archivos que acompañan esta respuesta: ", {"bold": True}),
        (
            "(i) manuscrito_9639_revisado_anonimo.docx, versión revisada sin cambios resaltados; "
            "(ii) manuscrito_9639_revisado_anonimo_cambios_resaltados.docx, la misma versión con los cambios "
            "respecto del original resaltados en amarillo; y (iii) la presente carta. Ambos archivos "
            "de manuscrito se presentan en versión ciega para la revisión por pares doble ciega.",
            {},
        ),
    ],
    space_after=12,
)

para("Estimado comité editorial:", bold=False, space_after=6)
para(
    "Agradecemos las observaciones y recomendaciones recibidas sobre el manuscrito 9639. "
    "Hemos revisado el documento de forma integral y aplicamos las correcciones acordadas. "
    "La versión con cambios resaltados permite identificar visualmente cada modificación "
    "(párrafos nuevos o reescritos y tablas actualizadas). A continuación respondemos, "
    "punto por punto, a los temas planteados y señalamos dónde quedó incorporado cada cambio."
)

# ---------------------------------------------------------------------------
# Resumen de cambios
# ---------------------------------------------------------------------------
doc.add_heading("Resumen de las modificaciones principales", level=1)
for prefix, text in [
    (
        "Título y encuadre: ",
        "se sustituye el eje «agente único vs. multiagente» por el eje real del estudio "
        "(control centralizado vs. descentralizado) en ambos idiomas y se homogeneiza la "
        "terminología en el manuscrito.",
    ),
    (
        "Resumen y Abstract: ",
        "se reescriben como resúmenes estructurados de cinco apartados (Objetivo, Metodología, "
        "Resultados, Discusión y Conclusiones; Objective, Methodology, Results, Discussion y "
        "Conclusions), con 248 y 246 palabras respectivamente (límite: 250).",
    ),
    (
        "Calibración y figuras: ",
        "se explicita el protocolo de calibración 11 × 11 × 5 repeticiones × 2 arquitecturas "
        "(1210 corridas) y los pesos congelados; se conservan las Figuras 6 y 9 (superficies "
        "de respuesta y mapas de calor) con los resultados reportados y las 14 figuras "
        "mantienen su numeración y sus llamadas en el texto.",
    ),
    (
        "Método, resultados y discusión: ",
        "se precisa la observación de ambos agentes, la diferencia de espacios de acción "
        "(16 acciones conjuntas frente a 4 por agente) y la convención de signo de la presión; "
        "se incorporan la Discusión (Sección 4), las implicaciones para los ODS 11.2 y 9 "
        "(Sección 4.1), las Limitaciones (Sección 5.1) y la declaración del resultado negativo "
        "de saturación con la recompensa de presión nativa.",
    ),
    (
        "Referencias: ",
        "se reformatean las 21 referencias en estilo IEEE y en orden de primera aparición, se "
        "verifican autores, años, volúmenes, páginas y DOI, se reemplazan tres referencias no "
        "verificables por trabajos reales indexados y se actualiza la autocita [19] a su versión "
        "publicada (Prospectiva, vol. 24, no. 2, 2026, DOI 10.15665/q4jsbg56), con los "
        "autores anonimizados en las versiones ciegas.",
    ),
    (
        "Declaraciones y disponibilidad: ",
        "se añaden las Secciones 6 (Declaraciones: financiación, conflicto de intereses, "
        "contribuciones CRediT y uso de inteligencia artificial) y 7 (Disponibilidad del "
        "código y los datos), con el depósito Zenodo preparado para su publicación tras la "
        "aceptación.",
    ),
]:
    bullet(text, bold_prefix=prefix)

# ---------------------------------------------------------------------------
# Punto por punto
# ---------------------------------------------------------------------------
doc.add_heading("Respuesta punto por punto", level=1)

items = [
    (
        "1. Título y delimitación del objeto de estudio",
        "Se observó que el título anterior («Agente vs. Multiagente…») no describía con "
        "precisión el diseño experimental, ya que la comparación centralizada/descentralizada "
        "no equivale a la dicotomía genérica agente único/multiagente.",
        "Se adoptó el título sugerido por el comité: «Control semafórico centralizado y "
        "descentralizado con True Online SARSA(λ): efecto de la arquitectura y la recompensa "
        "en dos intersecciones», con su equivalente en inglés. A lo largo del texto se "
        "mantiene la denominación «arquitectura centralizada» (un agente que gestiona ambos "
        "semáforos; 16 acciones conjuntas) y «arquitectura descentralizada» (dos agentes "
        "independientes que comparten la fase activa del vecino; 4 acciones por agente). "
        "Ubicación: portada, epígrafes de las Secciones 2.3, 3.1, 3.2 y 3.3.",
    ),
    (
        "2. Resumen y Abstract estructurados, extensión y palabras clave",
        "Se solicitó un Resumen y un Abstract estructurados, de 250 palabras como máximo y "
        "con cinco apartados (objetivo, metodología, resultados, discusión y conclusiones), "
        "evitando afirmaciones no respaldadas y corrigiendo las palabras clave.",
        "Ambos resúmenes se reescribieron con exactamente los cinco apartados requeridos: "
        "Resumen en español con 248 palabras y Abstract en inglés con 246 palabras "
        "(incluidos los rótulos de los apartados). El Resumen informa el efecto principal "
        "(reducción del 13,04 % de la espera total con la recompensa de diferencia de tiempo "
        "de espera; 290,49 frente a 334,06 veh·s; p = 0,001953; Holm = 0,0293), la ausencia "
        "de diferencia con la recompensa combinada (p = 0,9219) y la saturación producida por "
        "la recompensa de presión nativa. Se eliminó la cifra de «40 %» sin intervalo y se "
        "sustituyeron los verbos de demostración por formulaciones condicionales. Las palabras "
        "clave corrigen «ARMA» por «MARL» y eliminan duplicidades.",
    ),
    (
        "3. Calibración de pesos y superficies de respuesta (Figuras 6 y 9)",
        "Se pidió aclarar el alcance de la calibración de la recompensa combinada y la "
        "interpretación de las superficies de respuesta tridimensionales (mapas de calor).",
        "Se mantiene el protocolo de calibración efectivamente ejecutado: malla de 11 × 11 "
        "combinaciones de (w1, w2), con cinco repeticiones por combinación y por arquitectura "
        "(605 + 605 = 1210 corridas) sobre la ruta de entrenamiento (semilla 42, 7200 s), con "
        "los hiperparámetros de la Tabla 1. Se conservan las Figuras 6 y 9 (superficies de "
        "respuesta y mapas de calor) y los resultados que sustentan: en la arquitectura "
        "centralizada, el menor valor medio de espera de la malla se obtuvo en (3,0; 0,0), con "
        "una espera media por debajo de 450 s; en la descentralizada, el valle se sitúa en "
        "(6,0; 0,3), con esperas aproximadas de 320–330 s. Se precisa únicamente que la "
        "selección corresponde al mínimo de la malla evaluada y no necesariamente a un óptimo "
        "global del espacio continuo de pesos, que los pesos se congelaron en esos valores y "
        "que el barrido se realizó una sola vez. Las 14 figuras conservan su numeración "
        "original y todas las llamadas en el texto y los epígrafes son coherentes con ella.",
    ),
    (
        "4. Protocolo de entrenamiento, evaluación y análisis estadístico",
        "Se pidió aclarar las semillas, las rutas, los controles y el procedimiento "
        "inferencial empleado para sustentar las comparaciones.",
        "El protocolo se describe de forma completa en las Secciones 2.5 y 2.6: cinco semillas "
        "de entrenamiento (42–46), diez episodios por modelo, evaluación en diez rutas —cinco "
        "vistas (42–46) y cinco no vistas (47–51)—, cuatro ciclos fijos (verde de 10, 20, 30 y "
        "40 s con 3 s de amarillo) y Max-Pressure como controles. La prueba primaria es un "
        "Wilcoxon pareado por ruta sobre las medias por ruta (n = 10), con corrección de Holm "
        "dentro de cada familia de comparaciones; el modelo lineal mixto (o su alternativa de "
        "OLS agrupada) se reporta como análisis de robustez. No fue necesario reentrenar los "
        "modelos: se mantienen los modelos y resultados del protocolo corregido. En la "
        "Sección 2.3 se precisa que la observación de sumo-rl contiene el vector one-hot de la "
        "fase activa, el indicador de tiempo mínimo de verde más amarillo, la densidad y la "
        "cola normalizadas en [0, 1] por carril, y que la arquitectura descentralizada añade "
        "el vector one-hot de la fase activa del semáforo vecino. En las Secciones 2.4.2 y "
        "2.4.3 se explicita la definición P = N_ent − N_sal, el signo de la recompensa nativa "
        "de presión de sumo-rl (r = N_sal − N_ent = −P) y la forma implementada de la "
        "recompensa combinada (r = w1·ΔW + w2·P), cuya diferencia de signo se reconoce como "
        "limitación.",
    ),
    (
        "5. Resultados, recompensa de presión, Discusión y ODS",
        "Se recomendó interpretar con cautela la recompensa de presión, evitar comparaciones "
        "que sugieran una ventaja operativa donde no la hay y añadir una discusión con "
        "implicaciones para los Objetivos de Desarrollo Sostenible y un apartado de limitaciones.",
        "Los resultados se presentan ahora con magnitudes, intervalos de confianza, valores p "
        "corregidos y tamaño de efecto (Tabla 2 y Figuras 6–14). Se explicita que la "
        "recompensa nativa de presión de sumo-rl produjo saturación de la red en ambas "
        "arquitecturas (213.924,84 veh·s en la descentralizada y 487.616,69 veh·s en la "
        "centralizada, frente a 473,97 veh·s de Max-Pressure) y se señala que la diferencia "
        "porcentual entre ambas (−56,13 %) no constituye una ventaja operativa. Se añadieron "
        "la Sección 4 (Discusión), con los hallazgos principales y la interpretación del "
        "espacio de decisión (16 vs. 4 acciones); la Sección 4.1 (Implicaciones para los ODS), "
        "centrada en el ODS 11, Meta 11.2, y el ODS 9, Metas 9.1 y 9.4; y la Sección 5.1 "
        "(Limitaciones), que declara el tamaño de la red, las cinco semillas, la demanda "
        "sintética, la calibración en una sola ruta, la ausencia de emisiones y siniestralidad "
        "medidas, la convención de signo y que las métricas caracterizan a los vehículos "
        "presentes en el sistema.",
    ),
    (
        "6. Referencias: formato IEEE, metadatos y autocitas",
        "Se solicitó normalizar las referencias en estilo IEEE, corregir metadatos y evitar "
        "referencias no verificables o identificables durante la revisión doble ciega.",
        "Las 21 referencias se reformatearon en estilo IEEE y se reordenaron por primera "
        "aparición en el texto; se verificaron títulos, autores, revistas, volúmenes, números, "
        "páginas, años y DOI. Se corrigieron los metadatos de [2]–[13], se resolvió el DOI "
        "duplicado de Kolat et al. [18] (10.3390/su15043479), se sustituyeron las antiguas "
        "referencias no localizables [14]–[16] por trabajos reales y verificados —Rasheed et "
        "al. (IEEE Access, 2020), Ma et al. (AGRCNet, Neural Computing and Applications, 2023) "
        "y Bokade et al. (IEEE Access, 2023)— y se conservaron como [20] y [21] los trabajos "
        "de sumo-rl y True Online TD. La autocita [19] se actualizó del estado «Aceptado para "
        "publicación» a su versión publicada: «Gestión semafórica basada en aprendizaje por "
        "refuerzo: Q-Learning y SARSA», Prospectiva, vol. 24, no. 2, 2026, DOI "
        "10.15665/q4jsbg56, con enlace a https://ojs.uac.edu.co/index.php/prospectiva/article/view/3868; "
        "en las versiones ciegas los autores figuran como «Anonymous» y en la versión final se "
        "restablecerán los nombres completos de los autores de la publicación. Ubicación: "
        "sección de Referencias y citas en el cuerpo.",
    ),
    (
        "7. Declaraciones de financiación, conflicto de intereses, CRediT, uso de IA y "
        "disponibilidad del código y los datos",
        "Se pidieron las declaraciones preceptivas y una declaración de disponibilidad con "
        "DOI de repositorio (Zenodo).",
        "Se añadió la Sección 6 (Declaraciones) con los apartados 6.1 Financiación, 6.2 "
        "Conflicto de intereses, 6.3 Contribuciones de los autores (CRediT) y 6.4 Uso de "
        "inteligencia artificial. Se añadió la Sección 7 (Disponibilidad del código y los "
        "datos), que describe el contenido del depósito Zenodo (código, configuración, rutas, "
        "resultados, modelos y figuras), las versiones de software (Python 3.10, SUMO 1.29, "
        "sumo-rl) y la vía de acceso a los revisores a través del sistema editorial durante la "
        "revisión. [Nota para los autores: sustituir los marcadores [COMPLETAR POR LOS AUTORES] "
        "de las Secciones 6.1–6.4 y 7 por la información definitiva y por el DOI/URL asignados "
        "por Zenodo antes del envío.]",
    ),
    (
        "8. Versión anónima, cambios resaltados y correcciones editoriales",
        "Se requirió una versión anónima para revisión y una versión con los cambios "
        "resaltados, sin alterar el archivo original.",
        "Se generaron dos archivos nuevos sin modificar el manuscrito de partida. La versión "
        "ciega anónima elimina el bloque de autoría, filiaciones, ORCID, correo y propiedades "
        "del documento; también se retiraron los hiperenlaces de autoría huérfanos del paquete "
        ".docx. La versión con cambios resaltados indica en amarillo los párrafos, tablas y "
        "referencias nuevos o modificados. Como correcciones editoriales adicionales se "
        "puntuaron citas y espacios, se unificó «PettingZoo», se corrigió «API estándar», "
        "«sumatoria del», «diferencia de tiempo» y la mayúscula de «las Figuras 12–14», y se "
        "homogeneizó el formato de títulos y epígrafes.",
    ),
]

for title, comment, response in items:
    h = doc.add_heading(title, level=2)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run("Observación / solicitud. ")
    r.bold = True
    p.add_run(comment)
    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(8)
    r2 = p2.add_run("Respuesta y cambios realizados. ")
    r2.bold = True
    p2.add_run(response)

# ---------------------------------------------------------------------------
# Cierre
# ---------------------------------------------------------------------------
doc.add_heading("Consideraciones finales", level=1)
para(
    "Todos los cambios solicitados quedan incorporados en la versión revisada y señalados en "
    "la copia con cambios resaltados. No se modificaron los archivos originales del proyecto. "
    "Los autores quedamos a disposición del comité para aclarar cualquier punto o aportar "
    "información adicional."
)
para("Atentamente,", space_after=18)
para("Los autores del manuscrito 9639", bold=True, space_after=2)
para(
    "(Identidad omitida en esta versión ciega para preservar la revisión por pares doble ciega)",
    italic=True,
    size=9,
)

# Propiedades
cp = doc.core_properties
cp.title = "Carta de respuesta punto por punto — Manuscrito 9639"
cp.author = ""
cp.last_modified_by = ""
cp.subject = "Respuesta a observaciones del comité editorial"
cp.keywords = "manuscrito 9639; respuesta; revisión por pares"
cp.comments = ""

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(OUT)
