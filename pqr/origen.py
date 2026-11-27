"""Regla 5: el origen de un caso (usuario o una de las tres fuentes de la EPS).

Es EPS solo si se cumplen las tres condiciones: canal correo, remitente con dominio de la EPS
y una etiqueta en el asunto. Si falla cualquiera, el origen es "usuario".
"""
import re
import unicodedata

USUARIO = "usuario"
TUTELA = "tutela"
SUPERSALUD = "supersalud"
EPS_JURIDICO = "eps_juridico"
ORIGENES_EPS = (TUTELA, SUPERSALUD, EPS_JURIDICO)

CANAL_CORREO = "correo"

# Una palabra es una secuencia de a-z y 0-9 (solo ASCII); cualquier otro carácter separa palabras.
PALABRA = re.compile(r"[a-z0-9]+")


def palabras_del_asunto(asunto: str) -> list[str]:
    """Minúsculas, sin acentos (NFKD y se quitan las marcas combinantes) y partido en palabras."""
    descompuesto = unicodedata.normalize("NFKD", asunto.lower())
    sin_acentos = "".join(c for c in descompuesto if not unicodedata.combining(c))
    return PALABRA.findall(sin_acentos)


def etiqueta_del_asunto(palabras: list[str]) -> str | None:
    """La primera etiqueta que coincida, en este orden de prioridad: tutela, supersalud, jurídico."""
    if "tutela" in palabras:
        return TUTELA
    if "supersalud" in palabras or _super_seguido_de_salud(palabras):
        return SUPERSALUD
    if any(p.startswith("juridic") for p in palabras):
        return EPS_JURIDICO
    return None


def _super_seguido_de_salud(palabras: list[str]) -> bool:
    return any(a == "super" and b == "salud" for a, b in zip(palabras, palabras[1:]))


def dominio_del_remitente(remitente: str) -> str | None:
    """Lo que va después del último '@', sin espacios alrededor y en minúsculas. None si no hay '@'."""
    if "@" not in remitente:
        return None
    return remitente.rsplit("@", 1)[1].strip().lower()


def es_remitente_eps(remitente: str, dominios_eps: list[str]) -> bool:
    return dominio_del_remitente(remitente) in dominios_eps


def detectar_origen(canal: str, remitente: str, asunto: str, dominios_eps: list[str]) -> str:
    """Origen al abrir el caso: una fuente EPS solo si se cumplen las tres condiciones; si no, usuario."""
    if canal != CANAL_CORREO or not es_remitente_eps(remitente, dominios_eps):
        return USUARIO
    return etiqueta_del_asunto(palabras_del_asunto(asunto)) or USUARIO
