
import hashlib
import re
import unicodedata

from datetime import datetime


# Genera un identificador único a partir del título de una película.
# Primero elimina las diferencias entre mayúsculas, tildes y espacios,
# y después utiliza SHA-256 para obtener un identificador que permita
# reconocer la misma película en los distintos cines ABC.
def generar_id(titulo):

    texto = unicodedata.normalize(
        "NFKD",
        titulo.casefold()
    )

    texto = "".join(
        caracter
        for caracter in texto
        if not unicodedata.combining(caracter)
    )

    texto = re.sub(r"\s+", " ", texto).strip()

    identificador = hashlib.sha256(
        texto.encode("utf-8")
    ).hexdigest()[:20]

    return f"abc-{identificador}"

# Convierte los géneros de una película en una lista de textos.
# Admite tanto listas como cadenas de texto con varios géneros
# separados por distintos caracteres y elimina los espacios sobrantes.
def normalizar_generos(valor):

    if isinstance(valor, list):
        valores = valor

    elif isinstance(valor, str):
        valores = re.split(r"[,;/|]", valor)

    else:
        valores = []

    return [
        genero.strip()
        for genero in valores
        if isinstance(genero, str) and genero.strip()
    ]

# Adapta la duración de las películas a un formato común.
# Si recibe un número, añade la unidad de minutos. También acepta
# duraciones que ya vienen como texto y devuelve una cadena vacía
# cuando el valor no es válido.
def normalizar_duracion(valor):

    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return f"{int(valor)} min" if valor > 0 else ""

    if isinstance(valor, str):

        valor = valor.strip()

        if valor.isdigit():
            return f"{valor} min"

        return valor

    return ""

# Comprueba los distintos formatos en los que puede aparecer la
# fecha de estreno de una película y los convierte al formato
# año-mes-día. Si no reconoce la fecha, devuelve una cadena vacía.
def normalizar_fecha(valor):

    if not valor:
        return ""

    texto = str(valor).strip()

    formatos = [
        "%Y-%m-%d",
        "%Y-%m-%dT%H:%M:%S",
        "%d/%m/%Y",
        "%d-%m-%Y"
    ]

    for formato in formatos:
        try:
            fecha = datetime.strptime(texto, formato)
            return fecha.strftime("%Y-%m-%d")
        except ValueError:
            continue

    return ""

# Recibe los datos de una película obtenida de ABC y los transforma
# al formato común de CineData. Comprueba que tenga un título válido,
# genera su identificador y normaliza los géneros, la duración y la
# fecha de estreno antes de preparar los datos para SQLite.
def normalizar_pelicula_abc(pelicula):

    if not isinstance(pelicula, dict):
        raise ValueError("Película ABC no válida.")

    titulo = str(
        pelicula.get("name") or ""
    ).strip()

    if not titulo:
        raise ValueError(
            "La película no tiene título."
        )

    titulo_original = str(
        pelicula.get("originalName") or ""
    ).strip()

    return {
        "cadena": "ABC",
        "id_externo": generar_id(titulo),
        "titulo": titulo,
        "titulo_original": titulo_original,
        "generos": normalizar_generos(
            pelicula.get("genre")
        ),
        "duracion": normalizar_duracion(
            pelicula.get("length")
        ),
        "sinopsis": pelicula.get("synopsis") or "",
        "clasificacion": str(
            pelicula.get("rating") or ""
        ).strip(),
        "fecha_estreno": normalizar_fecha(
            pelicula.get("releaseDate")
        )
    }

# Recorre todas las películas obtenidas de un cine ABC y utiliza
# normalizar_pelicula_abc() para adaptar sus datos al formato común.
# También evita que se guarden películas repetidas utilizando
# sus identificadores y devuelve la lista de películas normalizadas.
def normalizar_peliculas_abc(peliculas):

    resultado = {}

    for pelicula in peliculas:

        normalizada = normalizar_pelicula_abc(
            pelicula
        )

        identificador = normalizada["id_externo"]

        # Evitar duplicados de una misma película
        resultado[identificador] = normalizada

    return list(resultado.values())
