"""Normalización del texto y términos de búsqueda fijados en docs/datos_secop.md (sección 4)."""
import re
import unicodedata

DANADO = "�"  # carácter de reemplazo en textos mal codificados


def normaliza(texto: str | None) -> str:
    if not texto:
        return ""
    t = texto.replace(DANADO, "_")
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.upper()
    t = re.sub(r"[^A-Z0-9_]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


# Una letra con tilde puede haber quedado como "_" (dañada) o haberse perdido.
O = "[O_]?"
A = "[A_]?"

CLAROS = {
    "inteligencia artificial": r"\bINTELIGENCIAS? ARTIFIC?I?AL(?:ES)?\b",
    "ia generativa": r"\bIA GENERATIVA\b",
    "chatgpt": r"\bCHAT ?GPT\b|\bGPT ?[0-9]",
    "openai": r"\bOPEN ?AI\b",
    "copilot": r"\bCOPILOT\b",
    "gemini": r"\bGOOGLE GEMINI\b|\bGEMINI DE GOOGLE\b",
    "aprendizaje automatico": rf"\bAPRENDIZAJE AUTOM{A}TICO\b",
    "aprendizaje de maquina": rf"\bAPRENDIZAJE DE M{A}QUINAS?\b",
    "machine learning": r"\bMACHINE LEARNING\b",
    "deep learning": r"\bDEEP LEARNING\b|\bAPRENDIZAJE PROFUNDO\b",
    "redes neuronales": r"\bRED(?:ES)? NEURONAL(?:ES)?\b",
    "vision artificial": rf"\bVISI{O}N ARTIFICIAL\b|\bVISI{O}N POR COMPUTADORA?\b",
    "modelos de lenguaje": r"\bMODELOS? DE LENGUAJE\b|\bLARGE LANGUAGE MODELS?\b|\bLLMS?\b",
    "lenguaje natural (procesamiento)": r"\bPROCESAMIENTO DEL? LENGUAJE NATURAL\b|\bNLP\b",
    "chatbot": r"\bCHAT ?BOTS?\b|\bBOTS? CONVERSACIONAL(?:ES)?\b|\bAGENTES? CONVERSACIONAL(?:ES)?\b",
    "asistente virtual inteligente": r"\bASISTENTES? VIRTUAL(?:ES)? INTELIGENTES?\b",
}

# "IA" (o "I A", de "I.A.") solo cuenta dentro de estas frases.
_IA = r"(?:IA|I A)"
IA_FRASES = [
    rf"\bINTELIGENCIAS? ARTIFIC?I?AL(?:ES)? {_IA}\b",
    rf"\b(?:DE|CON|EN|POR|SOBRE|LA|USO DE) {_IA}\b",
    rf"\b{_IA} (?:GENERATIVA|CONVERSACIONAL|APLICADA|RESPONSABLE|ETICA)\b",
    rf"\b(?:HERRAMIENTAS?|SOLUCION(?:ES)?|PLATAFORMAS?|MODELOS?|AGENTES?|ASISTENTES?|SISTEMAS?|SERVICIOS?)"
    rf" (?:DE |CON )?{_IA}\b",
]

DEBILES = {
    "ia suelta": rf"\b{_IA}\b",
    "asistente virtual": r"\bASISTENTES? VIRTUAL(?:ES)?\b",
    "lenguaje natural": r"\bLENGUAJE NATURAL\b",
}

_CLAROS = {k: re.compile(v) for k, v in CLAROS.items()}
_IA_FRASES = [re.compile(p) for p in IA_FRASES]
_DEBILES = {k: re.compile(v) for k, v in DEBILES.items()}


def aciertos(texto_norm: str) -> tuple[list[str], list[str]]:
    """Regla REGISTRADA (sección 4): (términos claros, términos débiles) en un texto ya normalizado."""
    claros = [k for k, p in _CLAROS.items() if p.search(texto_norm)]
    if any(p.search(texto_norm) for p in _IA_FRASES):
        claros.append("ia en frase")
    debiles = [] if claros else [k for k, p in _DEBILES.items() if p.search(texto_norm)]
    return claros, debiles


def posicion(texto_norm: str) -> int:
    """Posición del primer término claro (o -1)."""
    pos = [m.start() for p in list(_CLAROS.values()) + _IA_FRASES + _IA_ESTRICTAS
           for m in [p.search(texto_norm)] if m]
    return min(pos) if pos else -1


# --- Regla REVISADA para "IA" (sección 9, 2026-12-15) -------------------------------------------
# La lectura de la muestra mostró que casi todos los "IA" en frase eran "Ia" o "ia" escritos por "la".
# Ahora: (1) solo cuenta "IA" escrito en mayúsculas en el texto original; (2) en un texto que tiene
# minúsculas, vale con las frases de la sección 4; (3) en un texto todo en mayúsculas, donde no se
# distingue "IA" de "LA" mal escrito, solo valen frases propias de IA.
_ESTRICTAS = [
    rf"\b{_IA} (?:GENERATIVAS?|CONVERSACIONAL(?:ES)?|APLICADA|RESPONSABLE|ETICA)\b",
    rf"\b(?:HERRAMIENTAS?|SOLUCION(?:ES)?|PLATAFORMAS?|MODELOS?|AGENTES?|ASISTENTES?|SISTEMAS?|TECNOLOGIAS?|"
    rf"APLICACIONES|PROYECTOS?|INICIATIVAS?|CAPACIDADES|ESTRATEGIAS?|POLITICAS?|LABORATORIOS?|CENTROS?|"
    rf"ALFABETIZACION|FORMACION|CAPACITACION|CURSOS?|DIPLOMADOS?|TALLER(?:ES)?|COMPETENCIAS|USO) "
    rf"(?:DE|CON|EN|SOBRE) (?:LA )?{_IA}\b",
    rf"\b(?:BASAD[OA]S?|APOYAD[OA]S?|SOPORTAD[OA]S?) EN (?:LA )?{_IA}\b",
    rf"\b(?:POTENCIAD[OA]S?|ASISTID[OA]S?|IMPULSAD[OA]S?) (?:POR|CON) (?:LA )?{_IA}\b",
    rf"\bMEDIANTE (?:LA )?{_IA}\b",
    rf"\bINTELIGENCIAS? ARTIFIC?I?AL(?:ES)? {_IA}\b",
]
_IA_ESTRICTAS = [re.compile(p) for p in _ESTRICTAS]
_PARENTESIS_IA = re.compile(r"\(\s*I\.?\s?A\.?\s*\)")


def _enmascara(original: str) -> tuple[str, bool]:
    """Texto normalizado en mayúsculas donde cada "IA" que no estaba en mayúsculas pasa a "XX".
    Devuelve también si el texto original tenía minúsculas."""
    t = (original or "").replace(DANADO, "_")
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"\bI\.\s?A\.?(?=\W|$)", "IA", t)  # "I.A." -> "IA"
    t = re.sub(r"[^A-Za-z0-9_]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    con_minusculas = bool(re.search(r"[a-z]", t))
    t = re.sub(r"\b(?:Ia|ia|iA)\b", "XX", t)
    return t.upper(), con_minusculas


def aciertos_estrictos(original: str) -> tuple[list[str], list[str]]:
    """Regla REVISADA: (términos claros, términos débiles) en un campo de texto original."""
    norm = normaliza(original)
    claros = [k for k, p in _CLAROS.items() if p.search(norm)]
    masc, con_minusculas = _enmascara(original)
    frases = _IA_ESTRICTAS + (_IA_FRASES if con_minusculas else [])
    if _PARENTESIS_IA.search(original or "") or any(p.search(masc) for p in frases):
        claros.append("ia en frase")
    debiles = [] if claros else [k for k, p in _DEBILES.items() if p.search(norm)]
    return claros, debiles
